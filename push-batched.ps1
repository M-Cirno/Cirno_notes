#requires -Version 5.1
<#
  分批推送脚本（幂等、可重复执行）
  用法：
    .\push-batched.ps1 -DryRun                 # 只打印计划，不做任何推送
    .\push-batched.ps1                          # 实际执行
    .\push-batched.ps1 -RelayBranch xinghai-import -PushTag
    .\push-batched.ps1 -BaseRef pre-xinghai-import

  设计：
    1) 先把本地提交从旧到新逐个推到中转分支（每次只搬一个提交的增量），
       中转分支不触发部署工作流，只做对象搬运；
    2) 全部推完后切到 main 做 --ff-only 快进，再单独推一次 main，
       此时对象已在远端，只更新 ref，只触发一次部署；
    3) 可选推 tag。

  幂等：以远端中转分支当前指向为基准，已是其祖先的提交自动跳过。
  安全：禁止 --force / --force-with-lease / commit --amend / filter-branch；
        检测 .git/index.lock 与未提交改动，命中即拒绝执行。
#>

[CmdletBinding()]
param(
  [string]$RelayBranch = "xinghai-import",
  [string]$BaseRef = "pre-xinghai-import",
  [string]$MainBranch = "main",
  [string]$Remote = "origin",
  [switch]$PushTag,
  [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)

function Info([string]$t) { Write-Host $t -ForegroundColor Cyan }
function Warn([string]$t) { Write-Host $t -ForegroundColor Yellow }
function Die([string]$t) { Write-Host ""; Write-Host $t -ForegroundColor Red; exit 1 }

# ---------- 前置检查 ----------
if (Test-Path (Join-Path $PSScriptRoot '.git\index.lock')) {
  Die "存在 .git/index.lock：另一个 Git 操作正在进行或上次异常退出。确认没有 git 进程后手动删除该文件再重跑。"
}
if ((Test-Path (Join-Path $PSScriptRoot '.git\rebase-merge')) -or (Test-Path (Join-Path $PSScriptRoot '.git\rebase-apply'))) {
  Die "仓库处于 rebase 中间状态，请先完成或 abort 后再执行本脚本。"
}

$dirty = @(& git -c core.quotepath=false status --porcelain)
if ($dirty.Count -gt 0) {
  Warn "工作区不干净，拒绝执行（避免把未完成的改动卷进提交）："
  $dirty | Select-Object -First 20 | ForEach-Object { Write-Host "  $_" }
  Die "请先提交或还原改动，再重跑本脚本。"
}

$branch = (& git rev-parse --abbrev-ref HEAD).Trim()
if ($branch -ne $RelayBranch) {
  Die "当前分支是 '$branch'，不是中转分支 '$RelayBranch'。请先 git switch $RelayBranch。"
}

& git rev-parse --verify --quiet "$BaseRef" | Out-Null
if ($LASTEXITCODE -ne 0) { Die "找不到基准引用 '$BaseRef'。可用 -BaseRef 指定，例如 -BaseRef main。" }
$baseSha = (& git rev-parse "$BaseRef").Trim()

$commits = @(& git rev-list --reverse "$baseSha..HEAD")
if ($commits.Count -eq 0) { Info "没有需要推送的提交（$BaseRef..HEAD 为空）。"; exit 0 }

# ---------- 远端中转分支现状 ----------
$prevEap = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
& git fetch --quiet $Remote $RelayBranch 2>&1 | Out-Null
$ErrorActionPreference = $prevEap
$remoteRef = "$Remote/$RelayBranch"
$remoteHead = $null
& git rev-parse --verify --quiet $remoteRef | Out-Null
if ($LASTEXITCODE -eq 0) { $remoteHead = (& git rev-parse $remoteRef).Trim() }

# 中转分支尚不存在时，以远端主分支为基准估算增量（其对象已在远端）
$estimateBase = $remoteHead
if (-not $estimateBase) {
  $mainRef = "$Remote/$MainBranch"
  & git rev-parse --verify --quiet $mainRef | Out-Null
  if ($LASTEXITCODE -eq 0) { $estimateBase = (& git rev-parse $mainRef).Trim() }
}

# ---------- 体积估算 ----------
function Get-TransferBytes([string]$sha, [string]$excludeSha) {
  $revArgs = @('rev-list', '--objects', $sha)
  if ($excludeSha) { $revArgs += "^$excludeSha" }
  $lines = @(& git @revArgs 2>$null)
  if ($lines.Count -eq 0) { return [int64]0 }
  $ids = @()
  foreach ($l in $lines) { $ids += ($l -split ' ')[0] }
  if ($ids.Count -eq 0) { return [int64]0 }
  $sizes = @($ids | & git cat-file --batch-check='%(objectsize:disk)' 2>$null)
  $sum = [int64]0
  foreach ($s in $sizes) { if ($s -match '^\d+$') { $sum += [int64]$s } }
  return $sum
}

$plan = @()
$prev = $estimateBase
foreach ($sha in $commits) {
  $short = $sha.Substring(0, 7)
  $subject = (& git log -1 --pretty=%s $sha).Trim()
  $alreadyThere = $false
  if ($remoteHead) {
    & git merge-base --is-ancestor $sha $remoteHead 2>$null
    if ($LASTEXITCODE -eq 0) { $alreadyThere = $true }
  }
  if ($alreadyThere) {
    $plan += [pscustomobject]@{ Index = $plan.Count + 1; Sha = $short; Subject = $subject; Bytes = [int64]0; Action = 'skip(已推送)' }
    continue
  }
  $bytes = Get-TransferBytes $sha $prev
  $plan += [pscustomobject]@{ Index = $plan.Count + 1; Sha = $short; Subject = $subject; Bytes = $bytes; Action = 'push' }
  $prev = $sha
}

# ---------- 打印计划 ----------
Info "基准：$BaseRef = $($baseSha.Substring(0,7))　中转分支：$Remote/$RelayBranch　提交数：$($commits.Count)"
Write-Host ""
$plan | ForEach-Object {
  [pscustomobject]@{
    序号   = $_.Index
    提交   = $_.Sha
    预估体积 = ("{0:N2} MB" -f ($_.Bytes / 1MB))
    动作   = $_.Action
    说明   = $_.Subject
  }
} | Format-Table -AutoSize | Out-String -Width 200 | Write-Host

$totalBytes = 0
foreach ($p in $plan) { if ($p.Action -eq 'push') { $totalBytes += $p.Bytes } }
Info ("待推送合计约 {0:N2} MB" -f ($totalBytes / 1MB))

if ($DryRun) {
  Write-Host ""
  Info "DryRun：只打印计划，未执行任何推送。"
  Write-Host "随后将执行："
  Write-Host "  1) 逐个推送上述 push 项到 $Remote/$RelayBranch"
  Write-Host "  2) git switch $MainBranch && git merge --ff-only $RelayBranch && git push $Remote $MainBranch"
  if ($PushTag) { Write-Host "  3) git push $Remote refs/tags/$BaseRef" }
  exit 0
}

# ---------- 逐个推送 ----------
# git 会把进度写入 stderr，PowerShell 在 Stop 模式下会把它当终止错误；
# 这里改为 Continue，统一用 $LASTEXITCODE 判断成功与否。
$ErrorActionPreference = 'Continue'
$pushed = 0
foreach ($p in $plan) {
  if ($p.Action -ne 'push') { Write-Host ("跳过 {0}（已在远端）" -f $p.Sha) -ForegroundColor DarkGray; continue }
  $sha = (& git rev-parse $p.Sha).Trim()
  if ($p.Bytes -gt 45MB) {
    Warn ("提交 {0} 预估 {1:N2} MB，超过 45 MB，仍尝试推送（可能较慢）。" -f $p.Sha, ($p.Bytes / 1MB))
  }
  Info ("推送 {0} → {1}/{2} …" -f $p.Sha, $Remote, $RelayBranch)
  $sw = [System.Diagnostics.Stopwatch]::StartNew()
  & git push $Remote "${sha}:refs/heads/$RelayBranch"
  $code = $LASTEXITCODE
  $sw.Stop()
  if ($code -ne 0) {
    Write-Host ""
    Warn ("推送失败：{0}（已用时 {1:N1} s）" -f $p.Sha, $sw.Elapsed.TotalSeconds)
    Warn "已成功推送 $pushed 个提交。"
    Warn "续跑：修复网络或权限后重跑 .\push-batched.ps1（会自动跳过已推送提交）。"
    Warn "若提示 non-fast-forward，先执行 git fetch $Remote 再核对远端分支，禁止强推。"
    exit 1
  }
  $pushed++
  Info ("完成 {0}：{1:N2} MB，用时 {2:N1} s" -f $p.Sha, ($p.Bytes / 1MB), $sw.Elapsed.TotalSeconds)
}

Info "中转分支推送完成，共 $pushed 个提交。"

# ---------- 合并 main 并推送 ----------
Info "切换到 $MainBranch 并快进合并 $RelayBranch …"
& git switch $MainBranch
if ($LASTEXITCODE -ne 0) { Die "切换 $MainBranch 失败。" }
& git merge --ff-only $RelayBranch
if ($LASTEXITCODE -ne 0) { Die "无法 --ff-only 合并：$MainBranch 有分叉。请人工核对，禁止强推。" }

$sw = [System.Diagnostics.Stopwatch]::StartNew()
& git push $Remote $MainBranch
$code = $LASTEXITCODE
$sw.Stop()
if ($code -ne 0) { Die "推送 $MainBranch 失败（用时 $([math]::Round($sw.Elapsed.TotalSeconds,1)) s）。对象已在远端，修复后重跑本脚本即可。" }
Info ("已推送 {0}：对象已在远端，仅更新 ref，用时 {1:N1} s" -f $MainBranch, $sw.Elapsed.TotalSeconds)

if ($PushTag) {
  Info "推送 tag $BaseRef …"
  & git push $Remote "refs/tags/$BaseRef"
  if ($LASTEXITCODE -ne 0) { Die "推送 tag 失败。可单独重跑：git push $Remote refs/tags/$BaseRef" }
}

Write-Host ""
Info "全部完成。"
Write-Host ("  main = {0}" -f (& git rev-parse --short HEAD))
Write-Host ("  远端 = {0}" -f (& git rev-parse --short "$Remote/$MainBranch"))

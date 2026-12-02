#requires -Version 5.1
<#
  日常推送笔记到 GitHub（https）
  用法：
    .\push-notes.ps1
    .\push-notes.ps1 -Message "更新 RAG 笔记"
  说明：
    - 只允许在 main 分支、origin 指向 Cirno_notes 时运行；
    - 自动忽略 notes-src/，不会把草稿推上去；
    - 没有改动时直接退出（退出码 0），不会产生空提交；
    - 绝不使用 --force。
  常见异常：
    - 检测到 git 进程或 index.lock：等另一个 git 操作结束后重跑；
    - non-fast-forward：先 git pull --rebase origin main 再重跑；
    - push protection：按提示改掉密钥；如果是历史里的密钥，需要先改写历史；
    - 网络中断：直接重跑，已推送的对象不会重传。
#>

[CmdletBinding()]
param(
  [string]$Message
)

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)

function Info([string]$text) { Write-Host $text -ForegroundColor Cyan }
function Warn([string]$text) { Write-Host $text -ForegroundColor Yellow }
function Die([string]$text) {
  Write-Host ""
  Write-Host $text -ForegroundColor Red
  exit 1
}

# ---------- 防止和正在运行的 git / push 冲突 ----------
$gitProcesses = @(Get-Process -Name git -ErrorAction SilentlyContinue)
if ($gitProcesses.Count -gt 0) {
  Die "检测到 git 进程正在运行（可能正在 push/pull）。请等它结束后再重跑本脚本。"
}
if (Test-Path (Join-Path $PSScriptRoot '.git\index.lock')) {
  Die "存在 .git/index.lock，说明另一个 Git 操作正在进行，或上次异常退出。`n确认没有 git 进程后，可手动删除该文件再重跑。"
}

# ---------- 分支与 remote 检查 ----------
$branch = (& git rev-parse --abbrev-ref HEAD).Trim()
if ($branch -ne 'main') {
  Die "当前分支是 '$branch'，不是 main。请先执行 git checkout main。"
}

$origin = (& git remote get-url origin) 2>$null
if ($LASTEXITCODE -ne 0 -or -not $origin) {
  Die "找不到 origin remote。请确认 origin 指向 https://github.com/M-Cirno/Cirno_notes.git"
}
$normalized = $origin.Trim().TrimEnd('/') -replace '\.git$', ''
if ($normalized -ne 'https://github.com/M-Cirno/Cirno_notes') {
  Die "origin 指向 '$origin'，不是 https://github.com/M-Cirno/Cirno_notes.git。`n本脚本不会修改 origin，请先手动修正。"
}

# ---------- notes-src 必须被忽略 ----------
& git check-ignore -q notes-src
if ($LASTEXITCODE -ne 0) {
  Die "notes-src 没有被 .gitignore 忽略，拒绝继续（避免把草稿推上去）。`n请确认 .gitignore 中有 notes-src/。"
}

# ---------- 大文件检查 ----------
$allFiles = @(& git -c core.quotepath=false ls-files -co --exclude-standard)
$largeFiles = @()
foreach ($file in $allFiles) {
  if (-not (Test-Path -LiteralPath $file)) { continue }
  $length = (Get-Item -LiteralPath $file).Length
  if ($length -gt 45MB) {
    $largeFiles += [pscustomobject]@{
      Path = $file
      MB   = [math]::Round($length / 1MB, 1)
    }
  }
}

$hugeFiles = @($largeFiles | Where-Object { $_.MB -gt 90 })
if ($hugeFiles.Count -gt 0) {
  Warn "以下文件超过 90MB，GitHub 会拒绝（单文件硬上限 100MB）："
  $hugeFiles | ForEach-Object { Write-Host ("  {0,8:N1} MB  {1}" -f $_.MB, $_.Path) }
  Die "请先压缩或移出这些文件，再重跑本脚本。"
}
if ($largeFiles.Count -gt 0) {
  Warn "以下文件超过 45MB，push 可能较慢；如果再次卡住，请考虑分批或压缩："
  $largeFiles | ForEach-Object { Write-Host ("  {0,8:N1} MB  {1}" -f $_.MB, $_.Path) }
  Write-Host ""
}

# ---------- 是否有改动 ----------
$status = @(& git -c core.quotepath=false status --porcelain)
if ($status.Count -eq 0) {
  Info "没有需要提交的内容。"
  exit 0
}

# ---------- 提交 ----------
& git add -A
if ($LASTEXITCODE -ne 0) {
  Die "git add 失败。请查看上面的 git 输出。"
}

& git diff --cached --quiet
if ($LASTEXITCODE -eq 0) {
  Info "没有需要提交的内容。"
  exit 0
}

if (-not $Message -or $Message.Trim().Length -eq 0) {
  $Message = "notes: update $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
}

& git commit -m $Message
if ($LASTEXITCODE -ne 0) {
  Die "git commit 失败。请检查是否配置了 user.name / user.email。"
}

# ---------- 推送 ----------
Info "正在推送到 origin/main ..."
$log = [System.IO.Path]::GetTempFileName()
try {
  & git push origin main *> $log
  $pushCode = $LASTEXITCODE
  $output = @(Get-Content -LiteralPath $log -Encoding UTF8 -ErrorAction SilentlyContinue)
}
finally {
  Remove-Item -LiteralPath $log -Force -ErrorAction SilentlyContinue
}

$output | ForEach-Object { Write-Host $_ }

if ($pushCode -eq 0) {
  Info "推送成功。"
  exit 0
}

$text = ($output -join "`n")

if ($text -match 'push protection|GH013|secret|blocked') {
  Warn "GitHub 拦截了这次推送（疑似密钥/敏感信息）。"
  $detail = @($output | Where-Object { $_ -match '(?i)(file|path|line|——|—|secret)' })
  if ($detail.Count -gt 0) {
    Warn "被拦截的位置（来自 GitHub 输出）："
    $detail | Select-Object -First 30 | ForEach-Object { Write-Host "  $_" }
  }
  Warn "处理方式：把对应文件和行里的密钥替换成占位符；如果密钥已经进入历史，需要先改写历史再推。"
  Warn "不要使用 GitHub 的 bypass，否则密钥会进入远端历史。"
  exit 1
}

if ($text -match 'non-fast-forward|fetch first|rejected') {
  Warn "远端有本地没有的提交（non-fast-forward）。"
  Warn "通常先执行：git pull --rebase origin main，然后重跑本脚本。"
  Warn "如果你刚做过历史重写（所有 commit hash 都变了），rebase 不适用，需要先完成一次性强推。"
  exit 1
}

if ($text -match 'Could not resolve host|unable to access|Connection reset|timed out|RPC failed|early EOF|remote end hung up') {
  Warn "网络中断。直接重跑本脚本即可，已成功上传的对象不会重传。"
  exit 1
}

Die "推送失败。请查看上面的 git 输出，修复后重跑本脚本。"

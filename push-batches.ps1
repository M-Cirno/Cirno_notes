#requires -Version 5.1
<#
  分批推送脚本（HTTPS）
  ------------------------------------------------------------------
  作用：把当前单提交的内容拆成多个 <=45MB 的提交，逐批推到 origin/main，
        避免一次性上传 280MB+ 导致连接重置或卡住。
  用法：在仓库根目录执行  .\push-batches.ps1
  特点：
    - 自动跳过已提交、已推送的批次，可随时中断重跑；
    - 只上传新增对象，已成功的批次不会重复上传；
    - 不会删除任何笔记或图片。
#>

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

$branch       = 'push-batches'
$backup       = 'backup-single'
$remote       = 'origin'
$remoteBranch = 'main'
$limit        = 45MB

# git 输出按 UTF-8 解码，避免中文路径乱码
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
$OutputEncoding = [Console]::OutputEncoding

function Fail([string]$message) {
  Write-Host ""
  Write-Host $message -ForegroundColor Red
  Write-Host "已成功的批次都已保存在本地和远端；修复问题后直接重跑 .\push-batches.ps1 即可。" -ForegroundColor Yellow
  exit 1
}

$originUrl = (& git remote get-url $remote) 2>$null
if ($LASTEXITCODE -ne 0 -or -not $originUrl) {
  Fail "找不到 remote '$remote'，请先确认 origin 指向 https://github.com/M-Cirno/Cirno_notes.git"
}
if ($originUrl -notmatch '^https://') {
  Fail "origin 不是 HTTPS 地址：$originUrl。本脚本只走 HTTPS，请先把 origin 改成 HTTPS。"
}

$current = (& git rev-parse --abbrev-ref HEAD).Trim()

& git rev-parse --verify --quiet "refs/heads/$branch" > $null
$hasBatchBranch = ($LASTEXITCODE -eq 0)

$resumed = $hasBatchBranch

if (-not $hasBatchBranch) {
  # ---------- 全新开始：检查前置条件 ----------
  if ($current -ne 'main') {
    Fail "当前分支是 '$current'，不是 main。请先切回 main 再运行。"
  }

  $dirty = @(& git -c core.quotepath=false status --porcelain |
             Where-Object { $_ -notmatch 'push-batches\.ps1\s*$' })
  if ($dirty.Count -gt 0) {
    Fail "工作区不干净，请先提交或清理后再运行。`n$($dirty -join "`n")"
  }

  & git rev-parse --verify --quiet HEAD > $null
  if ($LASTEXITCODE -ne 0) {
    Fail "当前仓库没有提交，无法开始。"
  }

  $subjects = (& git log --format=%s)
  if ($subjects -match '(?m)^batch:') {
    Write-Host "检测到已有 batch:* 提交，脚本之前已经完成，无需重跑。" -ForegroundColor Green
    Write-Host "远端分支应为 main；如不确定，执行 git ls-remote origin refs/heads/main 核对。" -ForegroundColor Green
    exit 0
  }

  $commitCount = [int](& git rev-list --count HEAD)
  if ($commitCount -ne 1) {
    Fail "当前 main 有 $commitCount 个提交，不是预期的单提交。请先按之前的步骤重置为单提交。"
  }

  & git rev-parse --verify --quiet "refs/heads/$backup" > $null
  if ($LASTEXITCODE -ne 0) {
    & git branch $backup HEAD
    if ($LASTEXITCODE -ne 0) { Fail "创建备份分支 $backup 失败。" }
    Write-Host "已创建回滚分支：$backup（指向当前单提交）" -ForegroundColor Cyan
  }

  Write-Host "创建孤儿分支 $branch ..." -ForegroundColor Cyan
  & git checkout --orphan $branch
  if ($LASTEXITCODE -ne 0) { Fail "创建孤儿分支失败。" }

  # 清空索引，工作区文件保持不动，之后按批次重新 add
  & git rm -r --cached . 2>$null | Out-Null
}
else {
  # ---------- 中断后重跑：回到未完成分支 ----------
  if ($current -ne $branch) {
    Write-Host "切换到未完成的分支 $branch ..." -ForegroundColor Cyan
    & git checkout $branch
    if ($LASTEXITCODE -ne 0) { Fail "切换分支 $branch 失败。" }
  }

  # 清掉上次可能残留的暂存区（不动工作区），让文件重新变成待提交
  & git rev-parse --verify --quiet HEAD > $null
  if ($LASTEXITCODE -eq 0) {
    & git reset --quiet
    Write-Host "检测到未完成的分支 $branch，继续剩余批次。" -ForegroundColor Cyan
  }
}

# ---------- 发现所有 >2MB 的“图片”目录，作为大图池 ----------
$imgName  = [string][char]0x56FE + [string][char]0x7247
$notesDir = Join-Path $PSScriptRoot 'notes'

$pools = @()
if (Test-Path -LiteralPath $notesDir) {
  Get-ChildItem -LiteralPath $notesDir -Recurse -Directory -Force -ErrorAction SilentlyContinue |
    Where-Object {
      $_.Name -eq $imgName -and
      $_.FullName -notmatch '\\node_modules\\|\\\.vitepress\\dist\\|\\\.vitepress\\cache\\'
    } |
    ForEach-Object {
      $bytes = (Get-ChildItem -LiteralPath $_.FullName -Recurse -File -Force -ErrorAction SilentlyContinue |
                Measure-Object Length -Sum).Sum
      if ($bytes -gt 2MB) {
        $rel = 'notes/' + $_.FullName.Substring($notesDir.Length + 1).Replace('\', '/')
        $pools += [pscustomobject]@{ Rel = $rel; Bytes = [long]$bytes }
      }
    }
}
$pools = @($pools | Sort-Object Bytes -Descending)

Write-Host ""
Write-Host "大图片池（每个会按 45MB 再分片）：" -ForegroundColor Cyan
if ($pools.Count -eq 0) {
  Write-Host "  （没有发现 >2MB 的图片目录）"
} else {
  foreach ($p in $pools) {
    Write-Host ("  {0,8:N1} MB  {1}" -f ($p.Bytes / 1MB), $p.Rel)
  }
}
Write-Host ""

function Get-Untracked {
  & git -c core.quotepath=false ls-files --others --exclude-standard
}

function Test-InPool([string]$rel) {
  foreach ($p in $pools) {
    if ($rel.StartsWith($p.Rel + '/')) { return $true }
  }
  return $false
}

function Get-Size([string[]]$paths) {
  [long]$sum = 0
  foreach ($p in $paths) {
    $sum += (Get-Item -LiteralPath $p).Length
  }
  return $sum
}

function Get-Chunks([string[]]$paths) {
  $result = @()
  if (-not $paths -or $paths.Count -eq 0) { return }

  $current = New-Object System.Collections.Generic.List[string]
  [long]$currentSize = 0

  foreach ($p in ($paths | Sort-Object)) {
    $len = (Get-Item -LiteralPath $p).Length
    if ($current.Count -gt 0 -and ($currentSize + $len) -gt $limit) {
      $result += ,($current.ToArray())
      $current.Clear()
      $currentSize = 0
    }
    $current.Add($p)
    $currentSize += $len
  }

  if ($current.Count -gt 0) { $result += ,($current.ToArray()) }

  # 返回“数组的数组”，避免外层被管道展开
  if ($result.Count -eq 0) { return }
  return ,$result
}

function Push-Current {
  Write-Host "  推送 $branch -> $remote/$remoteBranch ..." -ForegroundColor DarkGray
  & git push --force $remote ("$branch" + ":" + $remoteBranch)
  if ($LASTEXITCODE -ne 0) {
    Fail "推送失败（git exit $LASTEXITCODE）。"
  }
}

# 编号从已有提交数继续
$script:batchNo = 0
& git rev-parse --verify --quiet HEAD > $null
if ($LASTEXITCODE -eq 0) {
  $script:batchNo = [int](& git rev-list --count HEAD)
}

# 重跑时先把本地已有、但上次没推成功的提交补推上去
if ($resumed) {
  & git rev-parse --verify --quiet HEAD > $null
  if ($LASTEXITCODE -eq 0) { Push-Current }
}

function New-Batch([string[]]$paths, [string]$label) {
  if (-not $paths -or $paths.Count -eq 0) { return }

  $size = Get-Size $paths
  $script:batchNo++

  $tmp = [System.IO.Path]::GetTempFileName()
  try {
    $content = (($paths -join "`0") + "`0")
    [System.IO.File]::WriteAllText($tmp, $content, (New-Object System.Text.UTF8Encoding($false)))
    & git add --pathspec-from-file="$tmp" --pathspec-file-nul
    if ($LASTEXITCODE -ne 0) { Fail "git add 失败（批次 $script:batchNo）。" }
  }
  finally {
    Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
  }

  & git diff --cached --quiet
  if ($LASTEXITCODE -eq 0) {
    Write-Host ("批次 {0:D2} 没有新增内容，跳过。" -f $script:batchNo) -ForegroundColor Yellow
    return
  }

  & git commit -m ("batch:{0:D2} {1}" -f $script:batchNo, $label) | Out-Null
  if ($LASTEXITCODE -ne 0) {
    Fail "git commit 失败（批次 $script:batchNo），请检查 user.name / user.email 配置。"
  }

  Write-Host ("批次 {0:D2}  {1}  文件 {2} 个  {3:N1} MB" -f `
      $script:batchNo, $label, $paths.Count, ($size / 1MB)) -ForegroundColor Green

  Push-Current
}

# ---------- 第 1 批：所有不属于大图池的内容（配置 / Markdown / 小图片） ----------
$all        = @(Get-Untracked)
$baseFiles  = @($all | Where-Object { -not (Test-InPool $_) })
$baseChunks = Get-Chunks $baseFiles

$baseIndex = 0
foreach ($chunk in $baseChunks) {
  $baseIndex++
  $label = if ($baseChunks.Count -gt 1) {
    "基础内容 第 $baseIndex/$($baseChunks.Count) 片"
  } else {
    "基础内容（配置 / Markdown / 小图片）"
  }
  New-Batch $chunk $label
}

# ---------- 后续批次：逐个图片池，每片 <=45MB ----------
$poolIndex = 0
foreach ($pool in $pools) {
  $poolIndex++
  $poolFiles = @(Get-Untracked | Where-Object { $_.StartsWith($pool.Rel + '/') })
  $chunks = Get-Chunks $poolFiles

  $chunkIndex = 0
  foreach ($chunk in $chunks) {
    $chunkIndex++
    $label = "图片池 $poolIndex/$($pools.Count) 第 $chunkIndex/$($chunks.Count) 片：$($pool.Rel)"
    New-Batch $chunk $label
  }
}

# ---------- 兜底：任何仍未提交的文件（正常情况为空） ----------
while ($true) {
  $rest = @(Get-Untracked)
  if ($rest.Count -eq 0) { break }

  $before = $rest.Count
  $restChunks = Get-Chunks $rest
  foreach ($chunk in $restChunks) {
    New-Batch $chunk "其余内容"
  }

  $after = @(Get-Untracked).Count
  if ($after -ge $before) {
    Fail "仍有 $after 个文件无法加入提交，已停止，避免无限循环。"
  }
}

# ---------- 收尾：未完成分支改名为 main ----------
& git branch -D main 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
  Fail "删除旧 main 分支失败，请手动确认当前分支和 main 的状态。"
}

& git branch -m $branch main
if ($LASTEXITCODE -ne 0) {
  Fail "把 $branch 改名为 main 失败。"
}

Write-Host ""
Write-Host "全部完成：本地 main 与远端 main 已更新为分批提交后的单线历史。" -ForegroundColor Green
Write-Host "下一步：" -ForegroundColor Green
Write-Host "  1) git ls-remote origin refs/heads/main    # 核对远端提交"
Write-Host "  2) 打开 GitHub Actions，确认 Deploy Notes to GitHub Pages 已成功"
Write-Host "  3) 回滚用备份分支：git checkout $backup"

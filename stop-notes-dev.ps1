#requires -Version 5.1
<#
  停止 notes 本地开发服务器
  用法：
    .\stop-notes-dev.ps1
  说明：
    - 读取 logs/dev.pid，结束整个进程树（cmd -> pnpm -> node/vitepress）；
    - 没有 PID 文件、进程已不存在时提示「未在运行」并正常退出；
    - PID 被其他进程复用时不会误杀；
    - 端口从 notes/package.json 的 dev 脚本读取（当前为 5175），停止后确认已释放。
  常见异常：
    - 端口仍被占用：可能不是本脚本启动的进程，脚本会打印占用 PID 供你确认；
    - 无法结束进程：可用管理员 PowerShell 重跑。
#>

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)

$logsDir = Join-Path $PSScriptRoot 'logs'
$pidFile = Join-Path $logsDir 'dev.pid'
$legacyPidFile = Join-Path $PSScriptRoot '.dev-server.pid'

function Get-DevPort {
  $packageFile = Join-Path $PSScriptRoot 'notes\package.json'
  if (Test-Path -LiteralPath $packageFile) {
    try {
      $json = Get-Content -LiteralPath $packageFile -Raw -Encoding UTF8 | ConvertFrom-Json
      $devScript = [string]$json.scripts.dev
      if ($devScript -match '--port\s+(\d+)') {
        return [int]$Matches[1]
      }
    }
    catch {
      # 读取失败时使用当前项目的默认值
    }
  }
  return 5175
}

$port = Get-DevPort

function Info([string]$text) { Write-Host $text -ForegroundColor Cyan }
function Warn([string]$text) { Write-Host $text -ForegroundColor Yellow }

function Test-Port([int]$portNumber) {
  $probes = @(
    @{ Family = [System.Net.Sockets.AddressFamily]::InterNetwork; Address = [System.Net.IPAddress]::Loopback },
    @{ Family = [System.Net.Sockets.AddressFamily]::InterNetworkV6; Address = [System.Net.IPAddress]::IPv6Loopback }
  )
  foreach ($probe in $probes) {
    $client = New-Object System.Net.Sockets.TcpClient -ArgumentList $probe.Family
    try {
      $task = $client.ConnectAsync($probe.Address, $portNumber)
      if ($task.Wait(500) -and $client.Connected) { return $true }
    }
    catch {
      # 当前地址族不可用，继续试下一个
    }
    finally {
      $client.Dispose()
    }
  }
  return $false
}

function Get-ProcessCommandLine([int]$processId) {
  $process = Get-CimInstance Win32_Process -Filter "ProcessId=$processId" -ErrorAction SilentlyContinue
  if ($null -eq $process) { return $null }
  return [string]$process.CommandLine
}

function Read-Pid([string]$path) {
  if (-not (Test-Path -LiteralPath $path)) { return $null }
  $raw = (Get-Content -LiteralPath $path -ErrorAction SilentlyContinue | Select-Object -First 1)
  if ($raw -match '^\d+$') { return [int]$raw }
  return $null
}

function Get-PortOwner([int]$portNumber) {
  try {
    $connection = Get-NetTCPConnection -LocalPort $portNumber -State Listen -ErrorAction Stop |
      Select-Object -First 1
    if ($null -ne $connection) { return [int]$connection.OwningProcess }
  }
  catch {
    $line = (& netstat -ano | Select-String ":$portNumber\s+.*LISTENING" | Select-Object -First 1)
    if ($line) {
      return [int](($line.Line -split '\s+')[-1])
    }
  }
  return $null
}

# 优先读取新位置；兼容旧位置的 PID 文件
$targetPid = Read-Pid $pidFile
$usedLegacy = $false
if ($null -eq $targetPid) {
  $targetPid = Read-Pid $legacyPidFile
  if ($null -ne $targetPid) { $usedLegacy = $true }
}

if (-not (Test-Path -LiteralPath $pidFile) -and -not (Test-Path -LiteralPath $legacyPidFile)) {
  Info "未在运行（没有 logs/dev.pid）。"
  exit 0
}

if ($null -eq $targetPid) {
  Warn "PID 文件内容无效，直接删除。"
  Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
  Remove-Item -LiteralPath $legacyPidFile -Force -ErrorAction SilentlyContinue
  exit 0
}

$process = Get-Process -Id $targetPid -ErrorAction SilentlyContinue
if ($null -eq $process) {
  Info "未在运行（PID $targetPid 已不存在）。"
  Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
  Remove-Item -LiteralPath $legacyPidFile -Force -ErrorAction SilentlyContinue
  exit 0
}

$commandLine = Get-ProcessCommandLine $targetPid
if (-not ($commandLine -match 'notes:dev|vitepress|pnpm')) {
  Warn "PID $targetPid 已被其他进程复用（命令行不包含 notes/vitepress/pnpm），不会结束它。"
  Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
  Remove-Item -LiteralPath $legacyPidFile -Force -ErrorAction SilentlyContinue
  Info "已清理过期的 PID 文件。"
  exit 0
}

Info "停止开发服务器进程树（PID $targetPid）..."
& taskkill.exe /PID $targetPid /T /F | Out-Null
if ($LASTEXITCODE -ne 0) {
  Warn "taskkill 返回非 0（进程可能已经退出）。"
}

Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $legacyPidFile -Force -ErrorAction SilentlyContinue

# 兜底：如果进程树没清干净，按端口找监听进程再确认一次
Start-Sleep -Milliseconds 500
if (Test-Port $port) {
  $ownerPid = Get-PortOwner $port
  if ($null -ne $ownerPid) {
    $ownerCommandLine = Get-ProcessCommandLine $ownerPid
    if ($ownerCommandLine -match 'notes:dev|vitepress|pnpm') {
      Warn "端口 $port 仍被 PID $ownerPid 占用，尝试结束该进程树..."
      & taskkill.exe /PID $ownerPid /T /F | Out-Null
    }
    else {
      Warn "端口 $port 被 PID $ownerPid 占用，但它的命令行不像 dev server，未结束。"
      Warn "如有需要，请手动确认：Get-CimInstance Win32_Process -Filter `"ProcessId=$ownerPid`""
      exit 1
    }
  }
}

# 等待端口释放
$released = $false
for ($i = 0; $i -lt 20; $i++) {
  if (-not (Test-Port $port)) { $released = $true; break }
  Start-Sleep -Milliseconds 500
}

if ($released) {
  Info "已停止，端口 $port 已释放。"
  exit 0
}

Warn "进程已结束，但端口 $port 仍在监听。请手动检查占用进程："
$ownerPid = Get-PortOwner $port
if ($null -ne $ownerPid) { Warn "  占用 PID：$ownerPid" }
exit 1

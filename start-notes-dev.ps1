#requires -Version 5.1
<#
  启动 notes 本地开发服务器
  用法：
    .\start-notes-dev.ps1
    .\start-notes-dev.ps1 -Open
  说明：
    - 已经在运行时不会重复启动，直接打印地址后退出；
    - 端口从 notes/package.json 的 dev 脚本读取（当前为 5175），并自动拼出访问地址；
    - 后台启动 cmd -> pnpm -> vitepress，不占用当前终端，也不继承输出；
    - PID 写入 logs/dev.pid，日志写入 logs/dev.log / logs/dev.err.log；
    - 最多等待 60 秒；超时会打印最后 20 行日志并结束进程树，不会无限等待。
  常见异常：
    - 缺少 node_modules 或 packages/helper/dist：先运行 pnpm install、pnpm stub:helper；
    - 端口被其他程序占用：先确认占用进程，或修改 notes/package.json 的 dev 端口；
    - 启动失败：查看 logs/dev.err.log 和 logs/dev.log。
#>

[CmdletBinding()]
param(
  [switch]$Open
)

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)

$logsDir = Join-Path $PSScriptRoot 'logs'
$pidFile = Join-Path $logsDir 'dev.pid'
$outLog  = Join-Path $logsDir 'dev.log'
$errLog  = Join-Path $logsDir 'dev.err.log'
$basePath = '/Cirno_notes/'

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
$url = "http://localhost:$port$basePath"

function Info([string]$text) { Write-Host $text -ForegroundColor Cyan }
function Warn([string]$text) { Write-Host $text -ForegroundColor Yellow }
function Die([string]$text) {
  Write-Host ""
  Write-Host $text -ForegroundColor Red
  exit 1
}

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

function Show-Logs {
  foreach ($file in @($outLog, $errLog)) {
    if (Test-Path -LiteralPath $file) {
      Write-Host "--- $file（最后 20 行）---" -ForegroundColor DarkGray
      Get-Content -LiteralPath $file -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host $_ }
    }
  }
}

# ---------- 依赖检查 ----------
$missing = @()
foreach ($relative in @('node_modules', 'notes\node_modules', 'packages\helper\dist')) {
  if (-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot $relative))) {
    $missing += $relative
  }
}
if ($missing.Count -gt 0) {
  Warn "缺少以下依赖或构建产物："
  $missing | ForEach-Object { Write-Host "  $_" }
  Die "请先运行：`n  pnpm install`n  pnpm stub:helper`n然后重跑本脚本。"
}

if (-not (Test-Path -LiteralPath $logsDir)) {
  New-Item -ItemType Directory -Path $logsDir -Force | Out-Null
}

# ---------- 迁移/清理旧位置的 PID 和日志 ----------
$legacyPidFile = Join-Path $PSScriptRoot '.dev-server.pid'
$legacyOutLog  = Join-Path $PSScriptRoot '.dev-server.log'
$legacyErrLog  = Join-Path $PSScriptRoot '.dev-server.err.log'
if (Test-Path -LiteralPath $legacyPidFile) {
  $legacyPid = Read-Pid $legacyPidFile
  $legacyAlive = $false
  if ($null -ne $legacyPid) {
    $legacyAlive = $null -ne (Get-Process -Id $legacyPid -ErrorAction SilentlyContinue)
  }
  if ($legacyAlive -and -not (Test-Path -LiteralPath $pidFile)) {
    Set-Content -LiteralPath $pidFile -Value $legacyPid -Encoding ASCII
    if ((Test-Path -LiteralPath $legacyOutLog) -and -not (Test-Path -LiteralPath $outLog)) {
      Move-Item -LiteralPath $legacyOutLog -Destination $outLog -Force
    }
    if ((Test-Path -LiteralPath $legacyErrLog) -and -not (Test-Path -LiteralPath $errLog)) {
      Move-Item -LiteralPath $legacyErrLog -Destination $errLog -Force
    }
  }
  Remove-Item -LiteralPath $legacyPidFile -Force -ErrorAction SilentlyContinue
  Remove-Item -LiteralPath $legacyOutLog -Force -ErrorAction SilentlyContinue
  Remove-Item -LiteralPath $legacyErrLog -Force -ErrorAction SilentlyContinue
}

# ---------- 已经在运行？ ----------
$existingPid = Read-Pid $pidFile
if ($null -ne $existingPid) {
  $process = Get-Process -Id $existingPid -ErrorAction SilentlyContinue
  if ($null -ne $process) {
    $commandLine = Get-ProcessCommandLine $existingPid
    if ($commandLine -match 'notes:dev|vitepress|pnpm') {
      if (Test-Port $port) {
        Info "开发服务器已经在运行（PID $existingPid）。"
        Info "日志：$outLog"
        Info "访问地址：$url"
        if ($Open) { Start-Process $url }
        exit 0
      }

      Warn "PID $existingPid 的进程还在，但端口 $port 尚未就绪，等待它启动..."
      $ready = $false
      $deadline = (Get-Date).AddSeconds(60)
      while ((Get-Date) -lt $deadline) {
        if (Test-Port $port) { $ready = $true; break }
        if ($process.HasExited) { break }
        Start-Sleep -Milliseconds 500
      }

      if ($ready) {
        Info "开发服务器已经在运行（PID $existingPid）。"
        Info "日志：$outLog"
        Info "访问地址：$url"
        if ($Open) { Start-Process $url }
        exit 0
      }

      Show-Logs
      if ($process.HasExited) {
        Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
      }
      Die "已有 dev server 进程（PID $existingPid）但 60 秒内端口 $port 仍未就绪。`n请先运行 .\stop-notes-dev.ps1，或查看上面的日志排查后再重试。"
    }

    Warn "PID 文件里的进程不是 dev server（PID 可能被复用），将忽略它并重新启动。"
    Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
  }
  else {
    Warn "PID 文件已过期（进程不存在），清理后重新启动。"
    Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
  }
}

# 端口已被占用但没有有效的 PID 文件
if (Test-Port $port) {
  Warn "端口 $port 已经在监听，可能是你手动启动的 dev server。"
  Warn "访问地址：$url"
  Warn "本脚本没有对应的 PID 文件，无法自动停止；如需停止请手动结束占用该端口的进程。"
  exit 0
}

# ---------- 启动 ----------
if (-not (Get-Command pnpm -ErrorAction SilentlyContinue)) {
  Die "找不到 pnpm。请先确认 pnpm 已安装并在 PATH 中。"
}

Info "启动开发服务器（pnpm notes:dev，端口 $port）..."
try {
  # 用 cmd 自己重定向到文件，Start-Process 不接管输出管道，启动后立即返回。
  $arguments = 'pnpm notes:dev 1>"logs\dev.log" 2>"logs\dev.err.log"'
  $process = Start-Process -FilePath 'cmd.exe' `
    -ArgumentList '/c', $arguments `
    -WorkingDirectory $PSScriptRoot `
    -WindowStyle Hidden `
    -PassThru
}
catch {
  Die "启动进程失败：$($_.Exception.Message)"
}

Set-Content -LiteralPath $pidFile -Value $process.Id -Encoding ASCII

$ready = $false
$deadline = (Get-Date).AddSeconds(60)
while ((Get-Date) -lt $deadline) {
  if (Test-Port $port) { $ready = $true; break }
  if ($process.HasExited) { break }
  Start-Sleep -Milliseconds 500
}

if (-not $ready) {
  Warn "端口 $port 在 60 秒内没有就绪。"
  Show-Logs
  if (-not $process.HasExited) {
    & taskkill.exe /PID $process.Id /T /F | Out-Null
  }
  Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
  Die "启动失败或超时。请根据上面的日志排查，修复后重跑本脚本。"
}

Info "开发服务器已启动（PID $($process.Id)）。"
Info "PID 文件：$pidFile"
Info "日志：$outLog"
Info "错误日志：$errLog"
Info "访问地址：$url"
if ($Open) { Start-Process $url }

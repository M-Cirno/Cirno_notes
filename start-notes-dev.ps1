#requires -Version 5.1
<#
  启动 / 重启 notes 本地开发服务器
  用法：
    .\start-notes-dev.ps1
    .\start-notes-dev.ps1 -Open
  说明：
    - 幂等重启：无论当前是否在运行，都先停止再启动；重复执行的结果始终是一个新启动的 dev server；
    - 停止逻辑复用 stop-notes-dev.ps1，不在本脚本复制停止代码，避免两份逻辑漂移；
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
$stopScript = Join-Path $PSScriptRoot 'stop-notes-dev.ps1'
$legacyPidFile = Join-Path $PSScriptRoot '.dev-server.pid'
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

# ---------- 幂等重启：先停后起 ----------
# 只要 PID 文件（含旧位置）或端口存在，就调用 stop 脚本做完整清理。
# 停止逻辑只在 stop-notes-dev.ps1 里维护一份，本脚本不复制。
$needsStop = (Test-Path -LiteralPath $pidFile) -or
             (Test-Path -LiteralPath $legacyPidFile) -or
             (Test-Port $port)

if ($needsStop) {
  Info "先停止现有开发服务器（如果有）..."
  & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $stopScript
  $stopExit = $LASTEXITCODE
  if ($stopExit -ne 0) {
    Die "停止现有服务失败（退出码 $stopExit）。`n端口 $port 可能被其他程序占用，请手动确认：`n  Get-NetTCPConnection -LocalPort $port -State Listen"
  }
  # stop 脚本正常情况下已删除 PID 文件；这里兜底清理，防止残留导致误判
  Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
  Remove-Item -LiteralPath $legacyPidFile -Force -ErrorAction SilentlyContinue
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

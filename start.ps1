# 一键在本机打开平台（单端口 5000：Flask 同时提供页面和接口）
# 用法：在项目根目录右键 -> “使用 PowerShell 运行”，或执行 .\start.ps1
# 前提：已经 npm run build 过（front\dist 存在），MySQL 服务在运行

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$url = 'http://localhost:5000'

# 1. 已经在跑就直接开浏览器
try {
    $health = Invoke-RestMethod "$url/api/health" -TimeoutSec 3
    if ($health.code -eq 200) {
        Write-Host "服务已在运行（数据库 $($health.database)），直接打开浏览器。" -ForegroundColor Green
        Start-Process $url
        exit 0
    }
} catch {
    # 没在跑，继续往下启动
}

# 2. 检查前端是否打包过
if (-not (Test-Path (Join-Path $root 'front\dist\index.html'))) {
    Write-Host '没有找到 front\dist，先打包前端：' -ForegroundColor Yellow
    Write-Host '  cd front; npm install; npm run build'
    exit 1
}

# 3. 找一个可用的 Python（优先用 conda 里的，PATH 里的 python 可能是商店空壳）
$python = $env:PYTHON
if (-not $python) {
    $candidates = @(
        'C:\Users\30952\Miniconda3\python.exe',
        "$env:USERPROFILE\Miniconda3\python.exe",
        "$env:USERPROFILE\anaconda3\python.exe"
    )
    $python = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $python) { $python = 'python' }

# 4. 检查 MySQL
$mysql = Get-Service MySQL80 -ErrorAction SilentlyContinue
if ($mysql -and $mysql.Status -ne 'Running') {
    Write-Host 'MySQL80 没有启动，尝试启动（可能需要管理员权限）…' -ForegroundColor Yellow
    try { Start-Service MySQL80 } catch { Write-Host "启动失败：$($_.Exception.Message)" -ForegroundColor Red }
}

# 5. 启动后端（新窗口，方便看日志；关掉那个窗口就停了服务）
Write-Host "启动后端：$python main.py" -ForegroundColor Cyan
Start-Process -FilePath $python -ArgumentList 'main.py' -WorkingDirectory (Join-Path $root 'back') -WindowStyle Normal

# 6. 等它起来再开浏览器
for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep -Milliseconds 500
    try {
        $health = Invoke-RestMethod "$url/api/health" -TimeoutSec 2
        if ($health.code -eq 200) {
            Write-Host "已就绪（数据库 $($health.database)），打开 $url" -ForegroundColor Green
            Start-Process $url
            exit 0
        }
    } catch { }
}

Write-Host '后端好像没起来，看看新开的那个窗口里的报错。' -ForegroundColor Yellow
exit 1

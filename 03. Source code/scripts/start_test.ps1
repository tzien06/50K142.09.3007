param([ValidateRange(1024,65535)][int]$Port = 8000)
$ErrorActionPreference = 'Stop'
$projectDirectory = Split-Path -Parent $PSScriptRoot
$pythonExecutable = Join-Path $projectDirectory '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonExecutable -PathType Leaf)) {
    throw 'Khong tim thay .venv. Xem huong dan tao moi truong trong README.md.'
}
$portProbe = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $Port)
$portProbe.ExclusiveAddressUse = $true
try {
    $portProbe.Start()
} catch {
    throw "Cong $Port dang duoc su dung. Dung server cu truoc khi chay lai, hoac chon -Port khac."
} finally {
    $portProbe.Stop()
}
$demoDirectory = Join-Path $projectDirectory 'artifacts\manual-test'
New-Item -ItemType Directory -Force -Path $demoDirectory | Out-Null
$demoDatabase = Join-Path $demoDirectory 'db.sqlite3'
$env:DEBUG = 'True'
$env:DATABASE_URL = 'sqlite:///' + $demoDatabase.Replace('\','/')
$env:ALLOWED_HOSTS = 'localhost,127.0.0.1,[::1]'
$env:CSRF_TRUSTED_ORIGINS = "http://localhost:$Port,http://127.0.0.1:$Port"
Push-Location -LiteralPath $projectDirectory
try {
    & $pythonExecutable manage.py migrate --noinput
    if ($LASTEXITCODE -ne 0) { throw 'Migration failed on the isolated demo database.' }
    & $pythonExecutable manage.py seed_demo --with-orders
    if ($LASTEXITCODE -ne 0) { throw 'Demo setup failed.' }
    & $pythonExecutable manage.py check
    if ($LASTEXITCODE -ne 0) { throw 'Django check failed.' }
    Write-Host "Demo: http://127.0.0.1:$Port/ - database: $demoDatabase"
    & $pythonExecutable manage.py runserver "127.0.0.1:$Port" --noreload
} finally {
    Pop-Location
}

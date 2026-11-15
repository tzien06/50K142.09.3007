param(
    [string]$BackupDirectory = '',
    [int]$Keep = 0
)
$ErrorActionPreference = 'Stop'
$projectDirectory = Split-Path -Parent $PSScriptRoot
$pythonExecutable = Join-Path $projectDirectory '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonExecutable -PathType Leaf)) {
    throw 'Khong tim thay Python trong .venv cua du an.'
}
if (-not $BackupDirectory) { $BackupDirectory = Join-Path $projectDirectory 'backups' }
Push-Location -LiteralPath $projectDirectory
try {
    & $pythonExecutable manage.py backup_db --output-dir $BackupDirectory --keep $Keep
    if ($LASTEXITCODE -ne 0) { throw "Backup failed: exit code $LASTEXITCODE" }
} finally {
    Pop-Location
}

param([string]$At = '02:00', [int]$Keep = 30)
$ErrorActionPreference = 'Stop'
if ($Keep -lt 0) { throw 'Keep must be non-negative.' }
$projectDirectory = Split-Path -Parent $PSScriptRoot
$pythonExecutable = Join-Path $projectDirectory '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonExecutable -PathType Leaf)) { throw 'Project Python executable not found.' }
$manageScript = Join-Path $projectDirectory 'manage.py'
$backupDirectory = Join-Path $projectDirectory 'backups'
$action = New-ScheduledTaskAction -Execute $pythonExecutable -Argument "`"$manageScript`" backup_db --output-dir `"$backupDirectory`" --keep $Keep" -WorkingDirectory $projectDirectory
$trigger = New-ScheduledTaskTrigger -Daily -At $At
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew
$identity = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$principal = New-ScheduledTaskPrincipal -UserId $identity -LogonType Interactive -RunLevel Limited
$taskName = 'NT-Dried-Seafood-Database-Backup'
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) {
    throw "Task $taskName already exists. Inspect it before changing its schedule."
}
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description 'Daily SQLite backup with SHA-256 and integrity check.'

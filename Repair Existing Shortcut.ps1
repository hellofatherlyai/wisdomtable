$ErrorActionPreference = "Stop"

$desktop = [Environment]::GetFolderPath("Desktop")
$shortcutPath = Join-Path $desktop "WisdomTable.lnk"

$launcherDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$batPath = Join-Path $launcherDir "WisdomTable.bat"
$icoPath = Join-Path $launcherDir "WisdomTable.ico"

if (!(Test-Path $shortcutPath)) {
    Write-Host "No existing WisdomTable shortcut found on desktop. Run Install Desktop Shortcut.ps1 instead."
    pause
    exit
}

$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut($shortcutPath)
$sc.TargetPath = "$env:WINDIR\System32\cmd.exe"
$sc.Arguments = "/c `"$batPath`""
$sc.WorkingDirectory = $launcherDir
if (Test-Path $icoPath) {
    $sc.IconLocation = "$icoPath,0"
}
$sc.Save()

Write-Host "Existing WisdomTable shortcut repaired."
pause

$ErrorActionPreference = "Stop"

$shortcutName = "WisdomTable.lnk"
$desktop = [Environment]::GetFolderPath("Desktop")
$launcherDir = Split-Path -Parent $MyInvocation.MyCommand.Path

$batPath = Join-Path $launcherDir "WisdomTable.bat"
$icoPath = Join-Path $launcherDir "WisdomTable.ico"
$shortcutPath = Join-Path $desktop $shortcutName

if (!(Test-Path $batPath)) {
    Write-Host ""
    Write-Host "Could not find WisdomTable.bat at:"
    Write-Host $batPath
    Write-Host ""
    pause
    exit
}

# Remove old shortcut if it exists so we do not keep a stale target/icon.
if (Test-Path $shortcutPath) {
    Remove-Item $shortcutPath -Force
}

$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut($shortcutPath)

# Use cmd.exe so BAT files launch reliably from shortcuts.
$sc.TargetPath = "$env:WINDIR\System32\cmd.exe"
$sc.Arguments = "/c `"$batPath`""
$sc.WorkingDirectory = $launcherDir
$sc.Description = "Launch WisdomTable Streamlit app on port 8515"

if (Test-Path $icoPath) {
    $sc.IconLocation = "$icoPath,0"
}

$sc.Save()

Write-Host ""
Write-Host "WisdomTable desktop shortcut recreated successfully."
Write-Host "Shortcut:"
Write-Host $shortcutPath
Write-Host ""
Write-Host "Shortcut target:"
Write-Host $batPath
Write-Host ""
Write-Host "Icon:"
Write-Host $icoPath
Write-Host ""
Write-Host "You may need to right-click the desktop and choose Refresh."
Write-Host ""
pause

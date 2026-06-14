WisdomTable Desktop Launcher v3

This fixes two issues:
1. The desktop shortcut points to WisdomTable.bat.
2. The desktop icon uses WisdomTable.ico instead of PNG, which Windows handles better.

Files:
- WisdomTable.bat
- Install Desktop Shortcut.ps1
- Repair Existing Shortcut.ps1
- WisdomTable.ico
- WisdomTable_icon.png

Install:
1. Unzip this folder.
2. Right-click Install Desktop Shortcut.ps1.
3. Choose Run with PowerShell.

If PowerShell blocks it:
1. Open PowerShell in this folder.
2. Run:

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
& ".\Install Desktop Shortcut.ps1"

The BAT file expects the app here:
%USERPROFILE%\OneDrive\Desktop\Apps\wisdomtable_app

The app should contain:
app.py
requirements.txt

If your app is somewhere else:
Right-click WisdomTable.bat, choose Edit, and change this line:

set APP_DIR=%USERPROFILE%\OneDrive\Desktop\Apps\wisdomtable_app

@echo off
title WisdomTable

REM WisdomTable Streamlit Launcher
REM This launches the app on port 8515.

set APP_DIR=%USERPROFILE%\OneDrive\Desktop\Apps\wisdomtable_app

if not exist "%APP_DIR%\app.py" (
    echo.
    echo WisdomTable app.py was not found at:
    echo %APP_DIR%
    echo.
    echo Fix:
    echo 1. Make sure the wisdomtable_app folder is here:
    echo    %USERPROFILE%\OneDrive\Desktop\Apps\wisdomtable_app
    echo.
    echo 2. Or right-click this BAT file, choose Edit, and change APP_DIR.
    echo.
    pause
    exit /b
)

cd /d "%APP_DIR%"

if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

python -m pip install -r requirements.txt

streamlit run app.py --server.port 8515

pause

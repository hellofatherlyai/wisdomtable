@echo off
title WisdomTable Launcher

REM Change this path if your WisdomTable app folder is somewhere else.
set APP_DIR=%USERPROFILE%\OneDrive\Desktop\Apps\wisdomtable_app

if not exist "%APP_DIR%\app.py" (
    echo WisdomTable app.py was not found at:
    echo %APP_DIR%
    echo.
    echo Edit this BAT file and update APP_DIR to the folder where app.py is located.
    pause
    exit /b
)

cd /d "%APP_DIR%"

REM Activate virtual environment if it exists.
if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

REM Install requirements if needed.
python -m pip install -r requirements.txt

REM Start the app.
streamlit run app.py

pause

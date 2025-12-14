@echo off
echo Starting Reminder Scheduler...
echo This will run in the background and check for upcoming hearings daily at 9:00 AM
echo.

cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found!
    echo Please run setup_all.bat first
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

echo Installing schedule package if needed...
pip install schedule

echo.
echo Starting scheduler...
echo Press Ctrl+C to stop
echo.

python -m app.scheduler_task

pause

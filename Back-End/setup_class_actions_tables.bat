@echo off
echo ========================================
echo Setting up Class Actions Tables
echo ========================================
echo.

cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found!
    echo Please run setup_all.bat first
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

python setup_class_actions_tables.py

echo.
echo ========================================
echo Setup Complete!
echo ========================================
pause

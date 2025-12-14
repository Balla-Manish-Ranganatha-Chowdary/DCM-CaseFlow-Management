@echo off
echo ============================================
echo Case Management System - Complete Setup
echo ============================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo ❌ Virtual environment not found!
    echo.
    echo Creating virtual environment...
    python -m venv venv
    echo ✅ Virtual environment created!
    echo.
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing/Updating dependencies...
pip install -r requirements.txt

echo.
echo ============================================
echo Step 1: Creating Database
echo ============================================
echo.
python create_database.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================
    echo Step 2: Importing Database Schema
    echo ============================================
    echo.
    echo Please choose how to import the schema:
    echo.
    echo Option 1: Use XAMPP phpMyAdmin (Recommended)
    echo   1. Open XAMPP Control Panel
    echo   2. Click 'Admin' next to MySQL
    echo   3. Select 'case_management' database
    echo   4. Click 'Import' tab
    echo   5. Choose file: database_schema.sql
    echo   6. Click 'Go'
    echo.
    echo Option 2: Use MySQL command line
    echo   Run: mysql -u root -p case_management ^< database_schema.sql
    echo.
    echo Press any key after you've imported the schema...
    pause > nul
    
    echo.
    echo ============================================
    echo ✅ Setup Complete!
    echo ============================================
    echo.
    echo To start the backend server, run:
    echo   uvicorn main:app --reload
    echo.
    echo Then open: http://127.0.0.1:8000/docs
    echo.
) else (
    echo.
    echo ❌ Database creation failed!
    echo Please check XAMPP MySQL is running and try again.
    echo.
)

pause

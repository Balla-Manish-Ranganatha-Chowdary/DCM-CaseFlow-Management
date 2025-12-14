@echo off
echo ============================================
echo FIX LOGIN CREDENTIALS
echo ============================================
echo.
echo This will fix all password hashes in the database
echo.

REM Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo ❌ Virtual environment not found!
    echo Please run setup_all.bat first
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Step 1: Fixing passwords...
echo.
python fix_passwords.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo Step 2: Testing credentials...
    echo.
    python test_credentials.py
    
    echo.
    echo ============================================
    echo ✅ Done!
    echo ============================================
    echo.
    echo If all tests passed, you can now:
    echo 1. Start backend: uvicorn main:app --reload
    echo 2. Login at: http://127.0.0.1:8000/docs
    echo.
) else (
    echo.
    echo ❌ Failed to fix passwords!
    echo.
    echo Please check:
    echo 1. XAMPP MySQL is running
    echo 2. Database 'case_management' exists
    echo 3. Run: python create_database.py
    echo.
)

pause

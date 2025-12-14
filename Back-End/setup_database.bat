@echo off
echo ============================================
echo Database Setup for Case Management System
echo ============================================
echo.
echo This script will help you set up the database.
echo.
echo Prerequisites:
echo 1. XAMPP MySQL must be running
echo 2. MySQL is accessible at localhost:3306
echo.
pause

echo.
echo Step 1: Creating database using MySQL command line...
echo.

mysql -u root -p -e "SOURCE database_schema.sql"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ Database created successfully!
    echo.
    echo Step 2: Verifying database...
    mysql -u root -p -e "USE case_management; SHOW TABLES;"
    echo.
    echo ============================================
    echo ✅ Setup Complete!
    echo ============================================
    echo.
    echo Next steps:
    echo 1. Activate virtual environment: venv\Scripts\activate
    echo 2. Run the backend: uvicorn main:app --reload
    echo.
    echo Login credentials are in database_schema.sql
    echo.
) else (
    echo.
    echo ❌ Error creating database!
    echo.
    echo Please check:
    echo 1. XAMPP MySQL is running
    echo 2. MySQL root password is correct
    echo 3. You have permissions to create databases
    echo.
)

pause

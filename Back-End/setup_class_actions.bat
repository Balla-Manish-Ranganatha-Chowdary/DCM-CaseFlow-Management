@echo off
echo Setting up Class Action Lawsuit Tables...
echo.

cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found!
    echo Please run setup_all.bat first
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

echo Creating class action tables in database...
python -c "from app.database import engine; from app.models import Base; Base.metadata.create_all(bind=engine); print('✅ Class action tables created successfully!')"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ Class action setup completed!
    echo.
    echo You can now:
    echo - Create class action lawsuits
    echo - Join existing class actions
    echo - View all class actions
    echo.
) else (
    echo.
    echo ❌ Error setting up class actions
    echo Please check your database connection
    echo.
)

pause

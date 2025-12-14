@echo off
echo ========================================
echo Class Actions Feature Verification
echo ========================================
echo.

echo Checking Backend Files...
if exist "Back-End\app\routers\class_actions.py" (
    echo [OK] Backend router exists
) else (
    echo [FAIL] Backend router missing
)

if exist "Back-End\setup_class_actions_tables.py" (
    echo [OK] Database setup script exists
) else (
    echo [FAIL] Database setup script missing
)

echo.
echo Checking Frontend Files...
if exist "Front-End\src\pages\UserClassActionsPage.jsx" (
    echo [OK] Class Actions page exists
) else (
    echo [FAIL] Class Actions page missing
)

if exist "Front-End\src\pages\CreateClassActionPage.jsx" (
    echo [OK] Create page exists
) else (
    echo [FAIL] Create page missing
)

if exist "Front-End\src\pages\ClassActionDetailPage.jsx" (
    echo [OK] Detail page exists
) else (
    echo [FAIL] Detail page missing
)

echo.
echo ========================================
echo Next Steps:
echo ========================================
echo 1. Run: cd Back-End
echo 2. Run: setup_class_actions_tables.bat
echo 3. Run: python main.py
echo 4. In new terminal: cd Front-End
echo 5. Run: npm run dev
echo 6. Login and click "Class Actions"
echo ========================================
pause

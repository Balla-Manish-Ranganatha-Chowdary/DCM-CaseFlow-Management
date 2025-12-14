@echo off
echo.
echo ============================================
echo   FIXING LOGIN CREDENTIALS
echo ============================================
echo.
echo This will fix the "Invalid credentials" error
echo.
pause

call venv\Scripts\activate.bat
python fix_passwords.py

echo.
echo ============================================
echo Testing if it worked...
echo ============================================
echo.
python test_credentials.py

echo.
echo ============================================
echo.
echo If all tests passed above, you're ready!
echo.
echo Start the backend with:
echo   uvicorn main:app --reload
echo.
echo Then login at: http://127.0.0.1:8000/docs
echo.
echo ============================================
pause

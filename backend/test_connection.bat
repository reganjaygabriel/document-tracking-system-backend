@echo off
echo ========================================
echo Testing Database Connection
echo ========================================
echo.

call venv\Scripts\activate

python test_db_connection.py

echo.
pause

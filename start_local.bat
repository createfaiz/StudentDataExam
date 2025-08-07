@echo off
echo ========================================
echo Starting Student Management System
echo ========================================
echo.

REM Check if virtual environment exists
if not exist venv (
    echo ERROR: Virtual environment not found
    echo Please run setup_windows.bat first
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist .env (
    echo Creating .env file from template...
    if exist .env.local (
        copy .env.local .env
    ) else (
        echo ERROR: No .env.local template found
        echo Please run setup_windows.bat first
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check database connection
echo Checking database connection...
python -c "
import os
from dotenv import load_dotenv
import psycopg2

load_dotenv()
try:
    conn = psycopg2.connect(
        host=os.getenv('PGHOST', 'localhost'),
        port=os.getenv('PGPORT', 5432),
        user=os.getenv('PGUSER', 'postgres'),
        password=os.getenv('PGPASSWORD', 'root'),
        database=os.getenv('PGDATABASE', 'student_management')
    )
    print('Database connection successful!')
    conn.close()
except Exception as e:
    print(f'Database connection failed: {e}')
    exit(1)
"

if %errorlevel% neq 0 (
    echo Please check your PostgreSQL installation and configuration
    pause
    exit /b 1
)

echo.
echo Starting Flask application...
echo Open your browser and go to: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

REM Start the application
python main.py

pause
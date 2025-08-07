@echo off
echo ========================================
echo Starting Student Management System
echo ========================================
echo.

REM Check if virtual environment exists
if not exist venv (
    echo ERROR: Virtual environment not found
    echo Please run setup_windows_fixed.bat first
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
        echo Please run setup_windows_fixed.bat first
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Test database connection and fix schema
echo Testing database connection and fixing schema...
python fix_database_schema.py

if %errorlevel% neq 0 (
    echo.
    echo Please check your PostgreSQL installation:
    echo 1. PostgreSQL service is running
    echo 2. Port 5432 is accessible
    echo 3. User 'postgres' with password 'root' exists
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
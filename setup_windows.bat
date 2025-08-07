@echo off
echo ========================================
echo Student Management System - Windows Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Check if PostgreSQL is running
echo Checking PostgreSQL connection...
python -c "import psycopg2; conn = psycopg2.connect(host='localhost', port=5432, user='postgres', password='root', database='postgres'); print('PostgreSQL connection successful'); conn.close()" 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Cannot connect to PostgreSQL
    echo Please ensure:
    echo 1. PostgreSQL is installed and running
    echo 2. Port 5432 is accessible
    echo 3. Master password is 'root'
    echo 4. User 'postgres' exists
    pause
    exit /b 1
)

echo PostgreSQL connection verified!
echo.

REM Create virtual environment
echo Creating virtual environment...
if exist venv (
    echo Virtual environment already exists, removing old one...
    rmdir /s /q venv
)
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing Python packages...
if exist local_requirements.txt (
    echo Installing from local_requirements.txt...
    pip install -r local_requirements.txt
) else (
    echo Installing individual packages...
    pip install flask flask-sqlalchemy flask-login flask-wtf werkzeug psycopg2-binary python-dotenv email-validator openpyxl pandas gunicorn
)

REM Create local environment file
echo Creating local environment configuration...
(
echo # Local Development Environment
echo DATABASE_URL=postgresql://postgres:root@localhost:5432/student_management
echo SESSION_SECRET=your-secret-key-change-in-production
echo FLASK_ENV=development
echo FLASK_DEBUG=1
echo PGHOST=localhost
echo PGPORT=5432
echo PGUSER=postgres
echo PGPASSWORD=root
echo PGDATABASE=student_management
) > .env.local

REM Create database
echo Creating database...
python -c "
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

try:
    # Connect to PostgreSQL server
    conn = psycopg2.connect(host='localhost', port=5432, user='postgres', password='root', database='postgres')
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    # Check if database exists
    cursor.execute(\"SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'student_management'\")
    exists = cursor.fetchone()
    
    if not exists:
        cursor.execute('CREATE DATABASE student_management')
        print('Database created successfully!')
    else:
        print('Database already exists!')
    
    cursor.close()
    conn.close()
except Exception as e:
    print(f'Error creating database: {e}')
    exit(1)
"

if %errorlevel% neq 0 (
    echo Failed to create database
    pause
    exit /b 1
)

echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo Next steps:
echo 1. Copy .env.local to .env: copy .env.local .env
echo 2. Run the application: start_local.bat
echo 3. Open browser: http://localhost:5000
echo.
echo Default admin credentials will be created on first run.
echo.
pause
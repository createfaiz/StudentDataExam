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
pip install flask flask-sqlalchemy flask-login flask-wtf werkzeug psycopg2-binary python-dotenv email-validator openpyxl pandas gunicorn

REM Create local environment file
echo Creating local environment configuration...
echo # Local Development Environment > .env.local
echo DATABASE_URL=postgresql://postgres:root@localhost:5432/student_management >> .env.local
echo SESSION_SECRET=your-secret-key-change-in-production >> .env.local
echo FLASK_ENV=development >> .env.local
echo FLASK_DEBUG=1 >> .env.local
echo PGHOST=localhost >> .env.local
echo PGPORT=5432 >> .env.local
echo PGUSER=postgres >> .env.local
echo PGPASSWORD=root >> .env.local
echo PGDATABASE=student_management >> .env.local

REM Create database setup script
echo Creating database...
echo import psycopg2 > temp_db_setup.py
echo from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT >> temp_db_setup.py
echo try: >> temp_db_setup.py
echo     conn = psycopg2.connect(host='localhost', port=5432, user='postgres', password='root', database='postgres') >> temp_db_setup.py
echo     conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT) >> temp_db_setup.py
echo     cursor = conn.cursor() >> temp_db_setup.py
echo     cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'student_management'") >> temp_db_setup.py
echo     exists = cursor.fetchone() >> temp_db_setup.py
echo     if not exists: >> temp_db_setup.py
echo         cursor.execute('CREATE DATABASE student_management') >> temp_db_setup.py
echo         print('Database created successfully!') >> temp_db_setup.py
echo     else: >> temp_db_setup.py
echo         print('Database already exists!') >> temp_db_setup.py
echo     cursor.close() >> temp_db_setup.py
echo     conn.close() >> temp_db_setup.py
echo except Exception as e: >> temp_db_setup.py
echo     print(f'Error creating database: {e}') >> temp_db_setup.py

python temp_db_setup.py
del temp_db_setup.py

if %errorlevel% neq 0 (
    echo Failed to create database - continuing anyway
)

REM Fix database schema to match Replit environment
echo Fixing database schema...
python fix_database_schema.py

echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo Next steps:
echo 1. Copy environment file: copy .env.local .env
echo 2. Run the application: start_local_fixed.bat
echo 3. Open browser: http://localhost:5000
echo.
echo Default admin credentials will be created on first run.
echo Username: admin
echo Password: admin123
echo.
pause
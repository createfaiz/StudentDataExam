@echo off
echo ========================================
echo DEBUG: Student Management System Setup
echo ========================================
echo.

echo Current directory: %CD%
echo.
echo Files in current directory:
dir /B
echo.

echo Checking for virtual environment...
if exist venv (
    echo ✓ Virtual environment found
    echo Contents of venv directory:
    dir venv /B
    echo.
    if exist venv\Scripts (
        echo ✓ Scripts directory found
        echo Contents of Scripts directory:
        dir venv\Scripts /B
        echo.
    ) else (
        echo ✗ Scripts directory not found
    )
) else (
    echo ✗ Virtual environment NOT found
    echo Please run setup_windows.bat first
)

echo.
echo Checking for environment files...
if exist .env (
    echo ✓ .env file found
    echo Contents of .env file:
    type .env
) else (
    echo ✗ .env file NOT found
)

if exist .env.local (
    echo ✓ .env.local file found
    echo Contents of .env.local file:
    type .env.local
) else (
    echo ✗ .env.local file NOT found
)

echo.
echo Checking Python installation...
python --version 2>nul
if %errorlevel% equ 0 (
    echo ✓ Python is available globally
) else (
    echo ✗ Python is NOT available globally
)

echo.
echo Checking PostgreSQL connection manually...
python -c "
try:
    import psycopg2
    print('✓ psycopg2 module is available')
    try:
        conn = psycopg2.connect(host='localhost', port=5432, user='postgres', password='root', database='postgres')
        print('✓ PostgreSQL server connection successful')
        conn.close()
        
        # Try connecting to the application database
        try:
            conn = psycopg2.connect(host='localhost', port=5432, user='postgres', password='root', database='student_management')
            print('✓ Application database connection successful')
            conn.close()
        except Exception as e:
            print(f'✗ Application database connection failed: {e}')
            print('  (This is normal if database hasnt been created yet)')
    except Exception as e:
        print(f'✗ PostgreSQL server connection failed: {e}')
except ImportError:
    print('✗ psycopg2 module NOT available - run setup_windows.bat')
" 2>nul

if %errorlevel% neq 0 (
    echo Error running Python database test
)

echo.
echo ========================================
echo Debug information complete
echo ========================================
pause
@echo off
echo ========================================
echo Student Management System - Quick Start
echo ========================================
echo.

echo This will set up and run the Student Management System locally.
echo.
echo Prerequisites:
echo - Python 3.8+ installed
echo - PostgreSQL installed and running
echo - PostgreSQL user 'postgres' with password 'root'
echo.
echo Press any key to continue, or Ctrl+C to cancel...
pause >nul

echo.
echo Step 1: Setting up the environment...
call setup_windows_fixed.bat

if %errorlevel% neq 0 (
    echo Setup failed. Please check the errors above.
    pause
    exit /b 1
)

echo.
echo Step 2: Copying environment configuration...
copy .env.local .env

echo.
echo Step 3: Starting the application...
call start_local_fixed.bat
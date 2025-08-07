#!/usr/bin/env python3
"""
Local setup script for Student Management System
Works on Linux, macOS, and Windows with Python and PostgreSQL
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def run_command(command, check=True, shell=False):
    """Run a command and return the result"""
    try:
        if platform.system() == 'Windows' and not shell:
            result = subprocess.run(command.split(), check=check, capture_output=True, text=True)
        else:
            result = subprocess.run(command, shell=True, check=check, capture_output=True, text=True)
        return result
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}")
        print(f"Error: {e.stderr}")
        if check:
            sys.exit(1)
        return e

def check_python():
    """Check if Python 3.8+ is installed"""
    try:
        result = run_command("python --version")
        version = result.stdout.strip().split()[1]
        major, minor = map(int, version.split('.')[:2])
        if major >= 3 and minor >= 8:
            print(f"✓ Python {version} found")
            return True
        else:
            print(f"✗ Python {version} found, but 3.8+ required")
            return False
    except:
        try:
            result = run_command("python3 --version")
            version = result.stdout.strip().split()[1]
            major, minor = map(int, version.split('.')[:2])
            if major >= 3 and minor >= 8:
                print(f"✓ Python {version} found (using python3)")
                return True
        except:
            pass
        print("✗ Python 3.8+ not found")
        return False

def check_postgresql():
    """Check if PostgreSQL is accessible"""
    try:
        import psycopg2
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            user='postgres',
            password='root',
            database='postgres'
        )
        print("✓ PostgreSQL connection successful")
        conn.close()
        return True
    except ImportError:
        print("✗ psycopg2 not installed, will install during setup")
        return True  # Will be installed
    except Exception as e:
        print(f"✗ PostgreSQL connection failed: {e}")
        print("Please ensure:")
        print("  1. PostgreSQL is installed and running")
        print("  2. Port 5432 is accessible")
        print("  3. Master password is 'root'")
        print("  4. User 'postgres' exists")
        return False

def create_virtual_environment():
    """Create Python virtual environment"""
    venv_path = Path("venv")
    if venv_path.exists():
        print("Virtual environment already exists, removing...")
        if platform.system() == 'Windows':
            run_command("rmdir /s /q venv", shell=True)
        else:
            run_command("rm -rf venv")
    
    print("Creating virtual environment...")
    python_cmd = "python" if platform.system() == 'Windows' else "python3"
    run_command(f"{python_cmd} -m venv venv")
    print("✓ Virtual environment created")

def get_pip_command():
    """Get the correct pip command for the platform"""
    if platform.system() == 'Windows':
        return "venv\\Scripts\\python -m pip"
    else:
        return "venv/bin/python -m pip"

def install_dependencies():
    """Install Python dependencies"""
    print("Upgrading pip...")
    pip_cmd = get_pip_command()
    run_command(f"{pip_cmd} install --upgrade pip")
    
    print("Installing dependencies...")
    # Install from requirements file if it exists
    if os.path.exists('local_requirements.txt'):
        print("Installing from local_requirements.txt...")
        run_command(f"{pip_cmd} install -r local_requirements.txt")
    else:
        packages = [
            "flask",
            "flask-sqlalchemy", 
            "flask-login",
            "flask-wtf",
            "werkzeug",
            "psycopg2-binary",
            "python-dotenv",
            "email-validator",
            "openpyxl",
            "pandas",
            "gunicorn"
        ]
        
        for package in packages:
            print(f"Installing {package}...")
            run_command(f"{pip_cmd} install {package}")
    
    print("✓ All dependencies installed")

def create_env_file():
    """Create local environment configuration"""
    env_content = """# Local Development Environment
DATABASE_URL=postgresql://postgres:root@localhost:5432/student_management
SESSION_SECRET=your-secret-key-change-in-production
FLASK_ENV=development
FLASK_DEBUG=1
PGHOST=localhost
PGPORT=5432
PGUSER=postgres
PGPASSWORD=root
PGDATABASE=student_management
"""
    
    with open('.env.local', 'w') as f:
        f.write(env_content)
    
    print("✓ Local environment file created (.env.local)")

def create_database():
    """Create the application database"""
    print("Creating database...")
    
    # Use the virtual environment's Python
    if platform.system() == 'Windows':
        python_cmd = "venv\\Scripts\\python"
    else:
        python_cmd = "venv/bin/python"
    
    db_script = """
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

try:
    # Connect to PostgreSQL server
    conn = psycopg2.connect(host='localhost', port=5432, user='postgres', password='root', database='postgres')
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    # Check if database exists
    cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'student_management'")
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
"""
    
    with open('temp_db_setup.py', 'w') as f:
        f.write(db_script)
    
    try:
        run_command(f"{python_cmd} temp_db_setup.py")
        print("✓ Database setup completed")
    finally:
        if os.path.exists('temp_db_setup.py'):
            os.remove('temp_db_setup.py')

def create_start_script():
    """Create platform-specific start script"""
    if platform.system() == 'Windows':
        # Windows batch file already created
        return
    
    start_script = """#!/bin/bash
echo "========================================"
echo "Starting Student Management System"
echo "========================================"
echo

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "ERROR: Virtual environment not found"
    echo "Please run setup_local.py first"
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    if [ -f ".env.local" ]; then
        cp .env.local .env
    else
        echo "ERROR: No .env.local template found"
        echo "Please run setup_local.py first"
        exit 1
    fi
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check database connection
echo "Checking database connection..."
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
    exit 1
"

if [ $? -ne 0 ]; then
    echo "Please check your PostgreSQL installation and configuration"
    exit 1
fi

echo
echo "Starting Flask application..."
echo "Open your browser and go to: http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo

# Start the application
python main.py
"""
    
    with open('start_local.sh', 'w') as f:
        f.write(start_script)
    
    # Make executable
    run_command("chmod +x start_local.sh")
    print("✓ Start script created (start_local.sh)")

def main():
    """Main setup function"""
    print("========================================")
    print("Student Management System - Local Setup")
    print("========================================")
    print()
    
    # Check prerequisites
    print("Checking prerequisites...")
    if not check_python():
        sys.exit(1)
    
    if not check_postgresql():
        sys.exit(1)
    
    print()
    
    # Setup steps
    try:
        create_virtual_environment()
        install_dependencies()
        create_env_file()
        create_database()
        create_start_script()
        
        print()
        print("========================================")
        print("Setup completed successfully!")
        print("========================================")
        print()
        print("Next steps:")
        print("1. Copy .env.local to .env:")
        if platform.system() == 'Windows':
            print("   copy .env.local .env")
            print("2. Run the application: start_local.bat")
        else:
            print("   cp .env.local .env")
            print("2. Run the application: ./start_local.sh")
        print("3. Open browser: http://localhost:5000")
        print()
        print("Default admin credentials will be created on first run.")
        
    except Exception as e:
        print(f"Setup failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
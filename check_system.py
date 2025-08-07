#!/usr/bin/env python3
"""
System checker for Student Management System
Verifies all prerequisites are met
"""

import sys
import subprocess
import platform

def check_python():
    """Check Python version"""
    print("Checking Python...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} - Need 3.8+")
        return False

def check_postgresql():
    """Check PostgreSQL connection"""
    print("Checking PostgreSQL...")
    try:
        import psycopg2
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            user='postgres',
            password='root',
            database='postgres'
        )
        print("✓ PostgreSQL connection - OK")
        conn.close()
        return True
    except ImportError:
        print("✗ psycopg2 package not installed")
        print("  Run: pip install psycopg2-binary")
        return False
    except Exception as e:
        print(f"✗ PostgreSQL connection failed: {e}")
        print("  Check:")
        print("  - PostgreSQL is running")
        print("  - Port 5432 is accessible")
        print("  - User 'postgres' exists with password 'root'")
        return False

def check_packages():
    """Check required packages"""
    print("Checking required packages...")
    required_packages = [
        'flask',
        'flask_sqlalchemy',
        'flask_login',
        'werkzeug',
        'psycopg2',
        'python_dotenv',
        'email_validator',
        'openpyxl',
        'pandas'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} - missing")
            missing.append(package)
    
    return len(missing) == 0, missing

def main():
    """Main check function"""
    print("========================================")
    print("Student Management System - System Check")
    print("========================================")
    print()
    
    all_good = True
    
    # Check Python
    if not check_python():
        all_good = False
    print()
    
    # Check PostgreSQL
    if not check_postgresql():
        all_good = False
    print()
    
    # Check packages
    packages_ok, missing = check_packages()
    if not packages_ok:
        all_good = False
        print(f"\nMissing packages: {', '.join(missing)}")
        print("Install them with:")
        print(f"pip install {' '.join(missing)}")
    print()
    
    # Final result
    if all_good:
        print("✓ All checks passed! System is ready.")
        print("You can now run the application.")
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
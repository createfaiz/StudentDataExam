#!/usr/bin/env python3
"""
Admin User Creation Script
Creates the default admin user for the Student Management System
"""

import os
import sys
from werkzeug.security import generate_password_hash

def create_admin_user():
    """Create admin user in the database"""
    try:
        # Import after ensuring the app context
        from app import app, db
        from models import User
        
        with app.app_context():
            # Check if admin user already exists
            existing_admin = User.query.filter_by(username='Admin').first()
            
            if existing_admin:
                print("✓ Admin user already exists!")
                print("Username: Admin")
                print("You can change the password by editing this script.")
                return
            
            # Create admin user
            admin_user = User(
                username='Admin',
                email='admin@example.com',
                first_name='System',
                last_name='Administrator',
                is_admin=True
            )
            
            # Set default password
            admin_user.password_hash = generate_password_hash('Khan@123')
            
            # Add to database
            db.session.add(admin_user)
            db.session.commit()
            
            print("✓ Admin user created successfully!")
            print("=" * 50)
            print("Admin User Created Successfully!")
            print("Username: Admin")
            print("Password: Khan@123")
            print("=" * 50)
            print("⚠️  IMPORTANT: Please change the default password after first login!")
            print("⚠️  These credentials are not shown on the login page for security.")
            print("You can create additional users from the admin panel.")
            
    except ImportError as e:
        print("❌ Error importing modules:")
        print(f"   {e}")
        print("\nMake sure you have:")
        print("1. Installed all dependencies (pip install -r requirements.txt)")
        print("2. Created the .env file with DATABASE_URL")
        print("3. Database is running and accessible")
        sys.exit(1)
        
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        print("\nPossible solutions:")
        print("1. Check database connection in .env file")
        print("2. Ensure database tables are created (run database setup first)")
        print("3. Verify database is running")
        sys.exit(1)

def check_environment():
    """Check if environment is properly set up"""
    # Check for .env file
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("\nCreate a .env file with the following content:")
        print("DATABASE_URL=postgresql://username:password@localhost:5432/student_management")
        print("SESSION_SECRET=your-secret-key-here")
        print("FLASK_ENV=development")
        print("FLASK_DEBUG=True")
        sys.exit(1)
    
    # Try to load environment variables
    try:
        # Load environment variables if .env exists
        if os.path.exists('.env'):
            from dotenv import load_dotenv
            load_dotenv()
        
        database_url = os.getenv('DATABASE_URL')
        if not database_url:
            print("❌ DATABASE_URL not found in .env file!")
            sys.exit(1)
            
        print("✓ Environment configuration loaded successfully")
        
    except ImportError:
        print("❌ python-dotenv not installed!")
        print("Install it with: pip install python-dotenv")
        sys.exit(1)

if __name__ == '__main__':
    print("Student Management System - Admin User Setup")
    print("=" * 50)
    
    # Check environment
    check_environment()
    
    # Create admin user
    create_admin_user()
    
    print("\nNext steps:")
    print("1. Start the application: python main.py")
    print("2. Visit: http://localhost:5000")
    print("3. Login with the credentials above")
    print("4. Create additional users from the admin panel")
# Student Data Management System - Local Setup Guide

## Overview
This is a comprehensive Flask-based web application for managing student data with PostgreSQL database storage. Follow this guide to set up and run the application on your local system.

## Prerequisites
Before setting up the application, ensure you have the following installed on your system:

### Required Software
1. **Python 3.8 or higher**
   - Download from: https://www.python.org/downloads/
   - Verify installation: `python --version` or `python3 --version`

2. **PostgreSQL Database**
   - Download from: https://www.postgresql.org/download/
   - During installation, remember the password you set for the 'postgres' user
   - Alternative: Use SQLite (see SQLite Setup section below)

3. **Git** (optional, for version control)
   - Download from: https://git-scm.com/downloads/

## Quick Installation (Automated)

### Easy Setup Script
Run the automated installation script:
```bash
python install_local.py
```
This script will:
- Check Python version
- Create virtual environment
- Install all required packages
- Set up database configuration
- Create admin user
- Provide startup instructions

## Manual Installation Steps

### Step 1: Download the Project
If you have the project files, place them in a folder on your local system.

### Step 2: Create Virtual Environment (Recommended)
```bash
# Navigate to your project directory
cd /path/to/your/project

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
# Install all required packages at once
pip install Flask==3.0.0 Flask-SQLAlchemy==3.1.1 Flask-Login==0.6.3 Flask-WTF==1.2.1 SQLAlchemy==2.0.23 psycopg2-binary==2.9.9 WTForms==3.1.1 email-validator==2.1.0 Werkzeug==3.0.1 python-dotenv==1.0.0

# OR for SQLite (easier setup):
pip install Flask Flask-SQLAlchemy Flask-Login Flask-WTF email-validator python-dotenv
```

### Step 4: Database Setup

#### Option A: PostgreSQL Setup (Recommended)
1. Create a new database:
```sql
-- Connect to PostgreSQL as superuser
psql -U postgres

-- Create database
CREATE DATABASE student_management;

-- Create user (optional)
CREATE USER student_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE student_management TO student_user;

-- Exit psql
\q
```

2. Create `.env` file in your project root:
```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/student_management
SESSION_SECRET=your-secret-key-here-change-this
FLASK_ENV=development
FLASK_DEBUG=True
```

#### Option B: SQLite Setup (Easier Alternative)
If you prefer not to install PostgreSQL, you can use SQLite:

1. Create `.env` file with SQLite:
```env
DATABASE_URL=sqlite:///student_management.db
SESSION_SECRET=your-secret-key-here-change-this
FLASK_ENV=development
FLASK_DEBUG=True
```

2. Update requirements for SQLite (remove psycopg2-binary):
```bash
pip install flask flask-sqlalchemy flask-login flask-wtf python-dotenv werkzeug email-validator
```

### Step 5: Initialize Database Tables
```bash
# Make sure your virtual environment is activated
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database tables created successfully!')"
```

### Step 6: Create Admin User
```bash
python create_admin.py
```

## Running the Application

### Start the Web Server
```bash
# Make sure your virtual environment is activated
python main.py
```

The application will be available at: http://localhost:5000

### Default Login Credentials
Created during setup - check your setup script output or create_admin.py results for login details.

## Project Structure
```
student-management/
├── templates/           # HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── search.html
│   ├── view_student.html
│   └── ...
├── app.py              # Flask application setup
├── main.py             # Application entry point
├── routes.py           # URL routes and handlers
├── models.py           # Database models
├── auth.py             # Authentication logic
├── create_admin.py     # Admin user creation script
├── .env                # Environment variables (you create this)
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Features
- **User Authentication**: Secure login system with admin privileges
- **Student Management**: Add, view, edit, and delete student records
- **Advanced Search**: Search by Student ID, name, city, phone, or email
- **Sequential Student IDs**: Auto-generated IDs (STU0001, STU0002, etc.)
- **Responsive Design**: Modern Bootstrap-based interface
- **Data Validation**: Email and phone number format validation
- **Pagination**: Handle large datasets efficiently

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Verify PostgreSQL is running: `pg_ctl status` or check Services on Windows
   - Check database credentials in `.env` file
   - Ensure database exists and is accessible

2. **Module Not Found Error**
   - Ensure virtual environment is activated
   - Install missing packages: `pip install package_name`

3. **Permission Denied Error**
   - On macOS/Linux, use `sudo` if needed
   - Check file permissions: `chmod +x filename`

4. **Port Already in Use**
   - Change port in main.py: `app.run(debug=True, host='0.0.0.0', port=5001)`
   - Kill existing process: `lsof -ti:5000 | xargs kill -9` (macOS/Linux)

### Performance Tips
- Use PostgreSQL for better performance with large datasets
- Enable database indexing for frequently searched fields
- Consider using Redis for session storage in production

## Development
- The application runs in debug mode by default
- Changes to Python files will automatically reload the server
- Check console output for error messages and logs

## Security Notes
- Change the `SESSION_SECRET` in `.env` file for production
- Use environment variables for sensitive data
- Enable HTTPS in production environments
- Regularly update dependencies for security patches

## Support
If you encounter issues:
1. Check the console output for error messages
2. Verify all prerequisites are installed correctly
3. Ensure database is running and accessible
4. Check file permissions and virtual environment activation

Happy coding! 🚀
# Student Data Management System

## Overview

This is a comprehensive Flask-based web application for managing student data with PostgreSQL database storage. The system provides full CRUD operations (Create, Read, Update, Delete), advanced search functionality, Excel import/export capabilities, and a professional table interface with pagination designed to handle large datasets (10,000+ records).

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes (August 2025)

- **Migration to Replit Environment**: Successfully migrated from Replit Agent to standard Replit environment (August 6, 2025)
- **UI Enhancement**: Transformed to modern white background theme with Inter font and professional styling (August 6, 2025)
- **Enhanced Student Fields**: Added comprehensive new fields for complete student management (August 6, 2025)
  - Class level dropdown (SSLC, 1st PUC, 2nd PUC, Graduation)
  - Payment status tracking (Fully Paid, Partially Paid, Not Paid)
  - Amount paid with currency formatting
  - Failed subjects count (0-6) with dynamic subject details
  - Subject name and exam date fields for each failed subject
- **Excel Import/Export**: Added comprehensive Excel functionality for bulk student data management (August 6, 2025)
  - Export search results to Excel with all new fields and proper formatting
  - Import multiple students from Excel with validation and error reporting
  - Download template feature with sample data including new fields
  - Column customization for export functionality
- **Advanced Search & Filtering**: Enhanced search capabilities with new field filters (August 6, 2025)
  - Class level filtering
  - Payment status filtering
  - Failed subjects count filtering
  - Customizable table columns with user preferences
  - Local storage for column display preferences
- **Database Schema Enhancement**: Extended Student model with new fields and JSON storage for failed subjects
- **Authentication System**: Simple username/password login system with session management (removed login credentials display)
- **Template Creation**: Built complete HTML template system with modern Bootstrap 5 light theme styling
- **User Management**: Admin panel for creating and managing user accounts with role-based access
- **Student Management**: Full CRUD operations with advanced search, pagination, and data validation
- **Security Improvements**: Proper Flask session configuration, password hashing, and protected routes
- **Professional UI**: Modern clean white design with subtle shadows and smooth transitions
- **Student View Pages**: Dedicated student detail pages with comprehensive information display
- **Sequential Student IDs**: Implemented auto-generated student IDs (STU0001, STU0002, etc.) with search functionality
- **Enhanced Search**: Added partial search across all student fields including new academic and payment fields
- **Improved Navigation**: Student names now link to comprehensive detail pages with quick actions and metadata
- **Local Development Setup**: Comprehensive local setup files for Windows and cross-platform development (August 6, 2025)
  - Windows batch files for automated setup and running
  - Cross-platform Python setup script
  - Local PostgreSQL database configuration
  - Environment template files for local development
  - Detailed instructions for testing locally with pgAdmin

## System Architecture

### Frontend Architecture
- **Template Engine**: Jinja2 templates with Bootstrap 5 dark theme for responsive UI
- **JavaScript**: Vanilla JavaScript for form validation and UI enhancements
- **Styling**: Custom CSS with Bootstrap integration for consistent design
- **Navigation**: Multi-page structure with index (add student), search, and results pages

### Backend Architecture
- **Framework**: Flask web framework with Python
- **Routing**: RESTful routes for student operations (add, search, view)
- **Data Validation**: Server-side validation for email and phone number formats
- **Session Management**: Flask sessions with configurable secret key
- **Logging**: Python logging for debugging and error tracking

### Data Storage
- **Primary Storage**: PostgreSQL database as the backend storage
- **ORM**: SQLAlchemy with Flask-SQLAlchemy for database operations
- **Models**: Extended Student model with comprehensive fields:
  - Basic info: name, email, phone, address, city, state, branch
  - Academic info: class level, failed subjects with details
  - Financial info: payment status, amount paid
  - Metadata: timestamps, creation tracking
- **JSON Storage**: Failed subjects stored as JSON for flexible subject/date tracking
- **Database Management**: Automatic table creation and migration support
- **Data Integrity**: Unique email constraints and proper field validation

### Database Configuration
- **PostgreSQL**: Cloud-hosted PostgreSQL database provided by Replit
- **Connection Management**: Automatic connection pooling and reconnection
- **Environment Variables**: DATABASE_URL and related PostgreSQL credentials

### Design Patterns
- **MVC Architecture**: Clear separation between models (models.py), views (templates), and controllers (app.py)
- **ORM Pattern**: SQLAlchemy models for database abstraction and type safety
- **Template Inheritance**: Base template system for consistent layout across pages
- **Form Validation**: Both client-side and server-side validation for data integrity
- **Error Handling**: Comprehensive error handling with user-friendly flash messages
- **Database Transactions**: Proper transaction management with rollback on errors

## External Dependencies

### Database Services
- **PostgreSQL**: Primary data storage and retrieval
- **Replit Database**: Cloud-hosted PostgreSQL instance

### Python Libraries
- **Flask**: Web framework for application structure
- **Flask-SQLAlchemy**: Database ORM and integration
- **SQLAlchemy**: Database toolkit and ORM
- **psycopg2-binary**: PostgreSQL database adapter

### Frontend Dependencies
- **Bootstrap 5**: UI framework with dark theme variant
- **Font Awesome**: Icon library for enhanced user interface
- **CDN Resources**: External hosting for CSS and JavaScript libraries

### Environment Configuration
- **DATABASE_URL**: PostgreSQL connection string
- **SESSION_SECRET**: Flask session security key
- **PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE**: PostgreSQL connection parameters

## Local Development Setup

### Local Setup Files
- **setup_windows.bat**: Windows automated setup script with PostgreSQL verification
- **setup_local.py**: Cross-platform Python setup script for Linux, macOS, and Windows
- **start_local.bat**: Windows application start script with database checks
- **start_local.sh**: Linux/macOS application start script
- **local_requirements.txt**: Python dependencies for local development
- **LOCAL_SETUP_INSTRUCTIONS.txt**: Comprehensive setup and testing guide

### Local Database Configuration
- **Host**: localhost
- **Port**: 5432
- **Username**: postgres
- **Password**: root (configurable)
- **Database**: student_management (auto-created)

### Local Testing Features
- Virtual environment isolation
- Automatic database creation and schema setup
- Environment variable templates
- PostgreSQL connection verification
- Development server with debug mode
- pgAdmin integration for database management
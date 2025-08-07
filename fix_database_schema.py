#!/usr/bin/env python3
"""
Database schema fix for local development
Adds missing columns that exist in Replit but not in local database
"""

import os
import sys
from dotenv import load_dotenv
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def main():
    # Load environment variables
    load_dotenv()
    
    # Database connection parameters
    db_params = {
        'host': os.getenv('PGHOST', 'localhost'),
        'port': os.getenv('PGPORT', 5432),
        'user': os.getenv('PGUSER', 'postgres'),
        'password': os.getenv('PGPASSWORD', 'root'),
        'database': os.getenv('PGDATABASE', 'student_management')
    }
    
    print("========================================")
    print("Fixing Database Schema")
    print("========================================")
    print()
    
    try:
        # Connect to database
        print(f"Connecting to database: {db_params['database']}")
        conn = psycopg2.connect(**db_params)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if students table exists
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'students'
            );
        """)
        
        table_exists = cursor.fetchone()[0]
        
        if not table_exists:
            print("Creating students table...")
            cursor.execute("""
                CREATE TABLE students (
                    id SERIAL PRIMARY KEY,
                    student_id VARCHAR(50) UNIQUE NOT NULL,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(120) UNIQUE NOT NULL,
                    phone VARCHAR(20) NOT NULL,
                    branch VARCHAR(100) NOT NULL,
                    address TEXT,
                    city VARCHAR(50),
                    state VARCHAR(50),
                    class_level VARCHAR(20),
                    payment_status VARCHAR(20) DEFAULT 'Not Paid',
                    amount_paid DECIMAL(10,2) DEFAULT 0.0,
                    failed_subjects_count INTEGER DEFAULT 0,
                    failed_subjects_details TEXT,
                    additional_details TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_by INTEGER
                );
            """)
            print("✓ Students table created successfully!")
        else:
            print("Students table exists, checking for missing columns...")
            
            # Check which columns exist
            cursor.execute("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'students' 
                AND table_schema = 'public';
            """)
            
            existing_columns = [row[0] for row in cursor.fetchall()]
            print(f"Existing columns: {existing_columns}")
            
            # Define required columns with their types
            required_columns = {
                'class_level': 'VARCHAR(20)',
                'payment_status': 'VARCHAR(20) DEFAULT \'Not Paid\'',
                'amount_paid': 'DECIMAL(10,2) DEFAULT 0.0',
                'failed_subjects_count': 'INTEGER DEFAULT 0',
                'failed_subjects_details': 'TEXT',
                'additional_details': 'TEXT',
                'created_by': 'INTEGER'
            }
            
            # Add missing columns
            for column_name, column_type in required_columns.items():
                if column_name not in existing_columns:
                    print(f"Adding missing column: {column_name}")
                    try:
                        cursor.execute(f"ALTER TABLE students ADD COLUMN {column_name} {column_type};")
                        print(f"✓ Added column: {column_name}")
                    except Exception as e:
                        print(f"✗ Error adding column {column_name}: {e}")
                else:
                    print(f"✓ Column already exists: {column_name}")
        
        # Check if users table exists and create if needed
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'users'
            );
        """)
        
        users_table_exists = cursor.fetchone()[0]
        
        if not users_table_exists:
            print("Creating users table...")
            cursor.execute("""
                CREATE TABLE users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(64) UNIQUE NOT NULL,
                    first_name VARCHAR(64),
                    last_name VARCHAR(64),
                    email VARCHAR(120),
                    password_hash VARCHAR(256) NOT NULL,
                    is_admin BOOLEAN DEFAULT FALSE,
                    active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_by INTEGER
                );
            """)
            print("✓ Users table created successfully!")
        
        # Verify final schema
        print("\nFinal schema verification:")
        cursor.execute("""
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns 
            WHERE table_name = 'students' 
            AND table_schema = 'public'
            ORDER BY ordinal_position;
        """)
        
        columns = cursor.fetchall()
        for column in columns:
            print(f"  {column[0]}: {column[1]} {'NULL' if column[2] == 'YES' else 'NOT NULL'} {f'DEFAULT {column[3]}' if column[3] else ''}")
        
        cursor.close()
        conn.close()
        
        print("\n========================================")
        print("Database schema fix completed successfully!")
        print("========================================")
        print("You can now start the application with: python main.py")
        
    except Exception as e:
        print(f"Error fixing database schema: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
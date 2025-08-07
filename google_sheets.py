import os
import logging
import gspread
from google.oauth2.service_account import Credentials
import json
from datetime import datetime

class GoogleSheetsManager:
    def __init__(self):
        """Initialize Google Sheets connection"""
        self.sheet = None
        self.worksheet = None
        self.setup_sheets()
    
    def setup_sheets(self):
        """Set up Google Sheets connection"""
        try:
            # Get credentials from environment variable
            creds_json = os.getenv('GOOGLE_SHEETS_CREDENTIALS')
            if not creds_json:
                logging.error("GOOGLE_SHEETS_CREDENTIALS environment variable not found")
                return False
            
            # Parse credentials
            try:
                creds_dict = json.loads(creds_json)
            except json.JSONDecodeError:
                logging.error("Invalid JSON in GOOGLE_SHEETS_CREDENTIALS")
                return False
            
            # Define the scope
            scope = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            
            # Create credentials
            credentials = Credentials.from_service_account_info(creds_dict, scopes=scope)
            
            # Initialize gspread client
            gc = gspread.authorize(credentials)
            
            # Get or create spreadsheet
            spreadsheet_id = os.getenv('GOOGLE_SHEETS_ID')
            if spreadsheet_id:
                try:
                    self.sheet = gc.open_by_key(spreadsheet_id)
                except gspread.SpreadsheetNotFound:
                    logging.error(f"Spreadsheet with ID {spreadsheet_id} not found")
                    return False
            else:
                # Create new spreadsheet
                self.sheet = gc.create('Student Data Management')
                logging.info(f"Created new spreadsheet: {self.sheet.url}")
            
            # Get or create worksheet
            try:
                self.worksheet = self.sheet.worksheet('Students')
            except gspread.WorksheetNotFound:
                self.worksheet = self.sheet.add_worksheet(title='Students', rows=1000, cols=10)
                # Add headers
                headers = ['Timestamp', 'Name', 'Email', 'Address', 'Phone', 'Additional Details']
                self.worksheet.append_row(headers)
                logging.info("Created new worksheet with headers")
            
            return True
            
        except Exception as e:
            logging.error(f"Error setting up Google Sheets: {str(e)}")
            return False
    
    def add_student(self, student_data):
        """Add a new student to the sheet"""
        try:
            if not self.worksheet:
                if not self.setup_sheets():
                    return False
            
            # Prepare row data
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            row_data = [
                timestamp,
                student_data.get('name', ''),
                student_data.get('email', ''),
                student_data.get('address', ''),
                student_data.get('phone', ''),
                student_data.get('additional_details', '')
            ]
            
            # Add row to sheet
            self.worksheet.append_row(row_data)
            logging.info(f"Added student: {student_data.get('name', '')}")
            return True
            
        except Exception as e:
            logging.error(f"Error adding student: {str(e)}")
            return False
    
    def search_students(self, search_name):
        """Search for students by name"""
        try:
            if not self.worksheet:
                if not self.setup_sheets():
                    return []
            
            # Get all records
            records = self.worksheet.get_all_records()
            
            # Filter by name (case-insensitive partial match)
            search_name_lower = search_name.lower()
            matching_students = []
            
            for record in records:
                if search_name_lower in record.get('Name', '').lower():
                    student = {
                        'timestamp': record.get('Timestamp', ''),
                        'name': record.get('Name', ''),
                        'email': record.get('Email', ''),
                        'address': record.get('Address', ''),
                        'phone': record.get('Phone', ''),
                        'additional_details': record.get('Additional Details', '')
                    }
                    matching_students.append(student)
            
            return matching_students
            
        except Exception as e:
            logging.error(f"Error searching students: {str(e)}")
            return []
    
    def get_all_students(self):
        """Get all students from the sheet"""
        try:
            if not self.worksheet:
                if not self.setup_sheets():
                    return []
            
            # Get all records
            records = self.worksheet.get_all_records()
            
            students = []
            for record in records:
                student = {
                    'timestamp': record.get('Timestamp', ''),
                    'name': record.get('Name', ''),
                    'email': record.get('Email', ''),
                    'address': record.get('Address', ''),
                    'phone': record.get('Phone', ''),
                    'additional_details': record.get('Additional Details', '')
                }
                students.append(student)
            
            return students
            
        except Exception as e:
            logging.error(f"Error getting all students: {str(e)}")
            return []
    
    def get_sheet_url(self):
        """Get the URL of the Google Sheet"""
        if self.sheet:
            return self.sheet.url
        return None

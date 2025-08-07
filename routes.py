from flask import render_template, request, redirect, url_for, flash, jsonify, send_file, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from sqlalchemy import or_
import logging
from datetime import datetime, timedelta
import secrets
import string

from models import Student, User
from auth import authenticate_user, admin_required


def register_routes(app, db):
    """Register all application routes"""

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """Handle user login"""
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            
            if not username or not password:
                flash('Please enter both username and password.', 'error')
                return render_template('login.html')
            
            user = authenticate_user(username, password)
            if user:
                login_user(user, remember=True)
                next_page = request.args.get('next')
                flash(f'Welcome back, {user.get_full_name()}!', 'success')
                return redirect(next_page) if next_page else redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password.', 'error')
        
        return render_template('login.html')

    @app.route('/logout')
    @login_required
    def logout():
        """Handle user logout"""
        logout_user()
        flash('You have been logged out successfully.', 'info')
        return redirect(url_for('login'))

    @app.route('/')
    @login_required
    def dashboard():
        """Main dashboard page"""
        # Get quick stats
        total_students = Student.query.count()
        recent_students = Student.query.filter(Student.created_at >= datetime.now() - timedelta(days=7)).count()
        total_users = User.query.count()
        
        return render_template('dashboard.html', 
                             total_students=total_students,
                             recent_students=recent_students,
                             total_users=total_users)

    @app.route('/add_student_form')
    @login_required
    def index():
        """Add student form page"""
        return render_template('index.html')

    @app.route('/add_student', methods=['POST'])
    @login_required
    def add_student():
        """Add a new student"""
        try:
            # Get form data
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            phone = request.form.get('phone', '').strip()
            branch = request.form.get('branch', '').strip()
            address = request.form.get('address', '').strip()
            city = request.form.get('city', '').strip()
            state = request.form.get('state', '').strip()
            additional_details = request.form.get('additional_details', '').strip()

            # Validate required fields
            class_level = request.form.get('class_level', '').strip()
            payment_status = request.form.get('payment_status', '').strip()
            
            if not all([name, email, phone, branch, address, city, state, class_level, payment_status]):
                flash('All required fields must be filled.', 'error')
                return redirect(url_for('index'))

            # Check if email already exists
            existing_student = Student.query.filter_by(email=email).first()
            if existing_student:
                flash('A student with this email already exists.', 'error')
                return redirect(url_for('index'))

            # Get new fields
            class_level = request.form.get('class_level', '').strip()
            payment_status = request.form.get('payment_status', '').strip()
            amount_paid = request.form.get('amount_paid', '0').strip()
            failed_subjects_count = int(request.form.get('failed_subjects_count', '0'))
            
            # Process failed subjects
            failed_subjects = []
            if failed_subjects_count > 0:
                for i in range(1, failed_subjects_count + 1):
                    subject_name = request.form.get(f'failed_subject_{i}_name', '').strip()
                    exam_date = request.form.get(f'failed_subject_{i}_date', '').strip()
                    if subject_name:  # Only add if subject name is provided
                        failed_subjects.append({
                            'subject_name': subject_name,
                            'exam_date': exam_date
                        })

            # Create new student with auto-generated ID
            student = Student(
                student_id=Student.generate_student_id(),
                name=name,
                email=email,
                phone=phone,
                branch=branch,
                address=address,
                city=city,
                state=state,
                additional_details=additional_details if additional_details else None,
                class_level=class_level,
                payment_status=payment_status,
                amount_paid=float(amount_paid) if amount_paid else 0.00,
                failed_subjects_count=len(failed_subjects),
                created_by=current_user.id
            )
            
            # Set failed subjects
            if failed_subjects:
                student.set_failed_subjects(failed_subjects)

            db.session.add(student)
            db.session.commit()

            flash(f'Student {name} added successfully!', 'success')
            return redirect(url_for('index'))

        except Exception as e:
            db.session.rollback()
            logging.error(f"Error adding student: {str(e)}")
            flash('An error occurred while adding the student. Please try again.', 'error')
            return redirect(url_for('index'))

    @app.route('/search')
    @login_required
    def search():
        """Search students page"""
        return render_template('search.html')

    @app.route('/search_students', methods=['GET', 'POST'])
    @login_required
    def search_students():
        """Handle advanced student search with pagination"""
        try:
            # Get search parameters
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 25, type=int)
            
            search_student_id = request.args.get('search_student_id', '').strip()
            search_name = request.args.get('search_name', '').strip()
            search_email = request.args.get('search_email', '').strip()
            search_phone = request.args.get('search_phone', '').strip()
            search_branch = request.args.get('search_branch', '').strip()
            search_city = request.args.get('search_city', '').strip()
            search_state = request.args.get('search_state', '').strip()
            quick_search = request.args.get('quick_search', '').strip()
            
            # Handle POST request (from form submission)
            if request.method == 'POST':
                search_student_id = request.form.get('search_student_id', '').strip()
                search_name = request.form.get('search_name', '').strip()
                search_email = request.form.get('search_email', '').strip()
                search_phone = request.form.get('search_phone', '').strip()
                search_branch = request.form.get('search_branch', '').strip()
                search_city = request.form.get('search_city', '').strip()
                search_state = request.form.get('search_state', '').strip()
                quick_search = request.form.get('quick_search', '').strip()
                per_page = request.form.get('per_page', 25, type=int)
                
                # Redirect to GET request with parameters
                return redirect(url_for('search_students', 
                                      search_student_id=search_student_id,
                                      search_name=search_name,
                                      search_email=search_email,
                                      search_phone=search_phone,
                                      search_branch=search_branch,
                                      search_city=search_city,
                                      search_state=search_state,
                                      quick_search=quick_search,
                                      per_page=per_page,
                                      page=1))
            
            # Build query with multiple search criteria
            query = Student.query
            
            # Handle quick search - searches across multiple fields including student_id
            if quick_search:
                query = query.filter(or_(
                    Student.student_id.ilike(f'%{quick_search}%'),
                    Student.name.ilike(f'%{quick_search}%'),
                    Student.email.ilike(f'%{quick_search}%'),
                    Student.phone.ilike(f'%{quick_search}%'),
                    Student.branch.ilike(f'%{quick_search}%'),
                    Student.city.ilike(f'%{quick_search}%'),
                    Student.state.ilike(f'%{quick_search}%')
                ))
            else:
                # Handle individual field searches
                if search_student_id:
                    query = query.filter(Student.student_id.ilike(f'%{search_student_id}%'))
                if search_name:
                    query = query.filter(Student.name.ilike(f'%{search_name}%'))
                if search_email:
                    query = query.filter(Student.email.ilike(f'%{search_email}%'))
                if search_phone:
                    query = query.filter(Student.phone.ilike(f'%{search_phone}%'))
                if search_branch:
                    query = query.filter(Student.branch.ilike(f'%{search_branch}%'))
                if search_city:
                    query = query.filter(Student.city.ilike(f'%{search_city}%'))
                if search_state:
                    query = query.filter(Student.state.ilike(f'%{search_state}%'))
            
            # Order by creation date and paginate
            query = query.order_by(Student.created_at.desc())
            students = query.paginate(page=page, per_page=per_page, error_out=False)
            
            # Create search summary
            search_params = {
                'student_id': search_student_id,
                'name': search_name,
                'email': search_email,
                'phone': search_phone,
                'branch': search_branch,
                'city': search_city,
                'state': search_state,
                'quick_search': quick_search
            }
            
            # Filter out empty search parameters for display
            active_filters = {k: v for k, v in search_params.items() if v}
            
            # Helper function for pagination URLs
            def get_pagination_url(page_num):
                return url_for('search_students', page=page_num, per_page=per_page, **search_params)
            
            return render_template('table_results.html', 
                                 students=students,
                                 active_filters=active_filters,
                                 per_page=per_page,
                                 get_pagination_url=get_pagination_url)

        except Exception as e:
            logging.error(f"Error in search_students: {str(e)}")
            flash('An error occurred during search. Please try again.', 'error')
            return redirect(url_for('search'))

    @app.route('/all_students')
    @login_required
    def all_students():
        """Display all students with pagination"""
        try:
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 25, type=int)
            
            students = Student.query.order_by(Student.created_at.desc()).paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            def get_pagination_url(page_num):
                return url_for('all_students', page=page_num, per_page=per_page)
            
            return render_template('table_results.html',
                                 students=students,
                                 active_filters={},
                                 per_page=per_page,
                                 get_pagination_url=get_pagination_url)

        except Exception as e:
            logging.error(f"Error in all_students: {str(e)}")
            flash('An error occurred while loading students. Please try again.', 'error')
            return redirect(url_for('dashboard'))

    @app.route('/api/student/<int:student_id>')
    @login_required
    def api_student_details(student_id):
        """API endpoint to get student details for modal view"""
        try:
            student = Student.query.get_or_404(student_id)
            return jsonify(student.to_dict())
        except Exception as e:
            logging.error(f"Error fetching student {student_id}: {str(e)}")
            return jsonify({'error': 'Student not found'}), 404

    @app.route('/view_student/<int:student_id>')
    @login_required
    def view_student(student_id):
        """View student details page"""
        try:
            student = Student.query.get_or_404(student_id)
            return render_template('view_student.html', student=student)
        except Exception as e:
            logging.error(f"Error viewing student {student_id}: {str(e)}")
            flash('An error occurred while loading student details. Please try again.', 'error')
            return redirect(url_for('all_students'))

    @app.route('/edit_student/<int:student_id>', methods=['GET', 'POST'])
    @login_required
    def edit_student(student_id):
        """Edit student information"""
        try:
            student = Student.query.get_or_404(student_id)
            
            if request.method == 'POST':
                # Get form data
                name = request.form.get('name', '').strip()
                email = request.form.get('email', '').strip()
                phone = request.form.get('phone', '').strip()
                branch = request.form.get('branch', '').strip()
                address = request.form.get('address', '').strip()
                city = request.form.get('city', '').strip()
                state = request.form.get('state', '').strip()
                additional_details = request.form.get('additional_details', '').strip()
                
                # Get new fields
                class_level = request.form.get('class_level', '').strip()
                payment_status = request.form.get('payment_status', '').strip()
                amount_paid = request.form.get('amount_paid', '0').strip()
                failed_subjects_count = int(request.form.get('failed_subjects_count', '0'))

                # Validate required fields
                if not all([name, email, phone, branch, address, city, state, class_level, payment_status]):
                    flash('All required fields must be filled.', 'error')
                    return render_template('edit_student.html', student=student)

                # Check if email already exists (except current student)
                existing_student = Student.query.filter(Student.email == email, Student.id != student_id).first()
                if existing_student:
                    flash('A student with this email already exists.', 'error')
                    return render_template('edit_student.html', student=student)

                # Process failed subjects
                failed_subjects = []
                if failed_subjects_count > 0:
                    for i in range(1, failed_subjects_count + 1):
                        subject_name = request.form.get(f'failed_subject_{i}_name', '').strip()
                        exam_date = request.form.get(f'failed_subject_{i}_date', '').strip()
                        if subject_name:  # Only add if subject name is provided
                            failed_subjects.append({
                                'subject_name': subject_name,
                                'exam_date': exam_date
                            })

                # Update student information
                student.name = name
                student.email = email
                student.phone = phone
                student.branch = branch
                student.address = address
                student.city = city
                student.state = state
                student.additional_details = additional_details if additional_details else None
                student.class_level = class_level
                student.payment_status = payment_status
                student.amount_paid = float(amount_paid) if amount_paid else 0.00
                student.failed_subjects_count = len(failed_subjects)
                student.updated_at = datetime.now()
                
                # Set failed subjects
                if failed_subjects:
                    student.set_failed_subjects(failed_subjects)
                else:
                    student.failed_subjects_details = None

                db.session.commit()
                flash(f'Student {name} updated successfully!', 'success')
                return redirect(url_for('all_students'))

            return render_template('edit_student.html', student=student)

        except Exception as e:
            db.session.rollback()
            logging.error(f"Error editing student {student_id}: {str(e)}")
            flash('An error occurred while editing the student. Please try again.', 'error')
            return redirect(url_for('all_students'))

    @app.route('/delete_student/<int:student_id>', methods=['POST'])
    @login_required
    def delete_student(student_id):
        """Delete a student"""
        try:
            student = Student.query.get_or_404(student_id)
            student_name = student.name
            
            db.session.delete(student)
            db.session.commit()
            
            flash(f'Student {student_name} deleted successfully!', 'success')
            return redirect(url_for('all_students'))

        except Exception as e:
            db.session.rollback()
            logging.error(f"Error deleting student {student_id}: {str(e)}")
            flash('An error occurred while deleting the student. Please try again.', 'error')
            return redirect(url_for('all_students'))

    @app.route('/admin_panel')
    @admin_required
    def admin_panel():
        """Admin panel main page"""
        return render_template('admin_panel.html')

    @app.route('/manage_users')
    @admin_required
    def manage_users():
        """Admin page to manage users"""
        users = User.query.order_by(User.created_at.desc()).all()
        return render_template('manage_users.html', users=users)

    @app.route('/add_user', methods=['POST'])
    @admin_required
    def add_user():
        """Add a new user"""
        try:
            username = request.form.get('username', '').strip()
            first_name = request.form.get('first_name', '').strip()
            last_name = request.form.get('last_name', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            is_admin = request.form.get('is_admin') == 'on'

            if not username or not password:
                flash('Username and password are required.', 'error')
                return redirect(url_for('manage_users'))

            # Check if username already exists
            existing_user = User.query.filter_by(username=username).first()
            if existing_user:
                flash('Username already exists.', 'error')
                return redirect(url_for('manage_users'))

            # Create new user
            user = User(
                username=username,
                first_name=first_name if first_name else None,
                last_name=last_name if last_name else None,
                email=email if email else None,
                is_admin=is_admin,
                created_by=current_user.id
            )
            user.set_password(password)

            db.session.add(user)
            db.session.commit()

            flash(f'User {username} created successfully!', 'success')
            return redirect(url_for('manage_users'))

        except Exception as e:
            db.session.rollback()
            logging.error(f"Error adding user: {str(e)}")
            flash('An error occurred while creating the user. Please try again.', 'error')
            return redirect(url_for('manage_users'))

    @app.route('/reset_password/<int:user_id>', methods=['POST'])
    @admin_required
    def reset_password(user_id):
        """Reset user password"""
        try:
            user = User.query.get_or_404(user_id)
            if user.username == 'Admin':
                flash('Cannot reset admin password.', 'error')
                return redirect(url_for('manage_users'))

            # Generate new password
            new_password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))
            user.set_password(new_password)
            db.session.commit()

            flash(f'Password reset for {user.username}. New password: {new_password}', 'success')
            return redirect(url_for('manage_users'))

        except Exception as e:
            db.session.rollback()
            logging.error(f"Error resetting password: {str(e)}")
            flash('An error occurred while resetting password.', 'error')
            return redirect(url_for('manage_users'))

    @app.route('/toggle_user/<int:user_id>', methods=['POST'])
    @admin_required
    def toggle_user(user_id):
        """Toggle user active status"""
        try:
            user = User.query.get_or_404(user_id)
            if user.username == 'Admin':
                flash('Cannot modify admin user.', 'error')
                return redirect(url_for('manage_users'))

            user.active = not user.active
            db.session.commit()

            status = 'activated' if user.active else 'deactivated'
            flash(f'User {user.username} {status} successfully.', 'success')
            return redirect(url_for('manage_users'))

        except Exception as e:
            db.session.rollback()
            logging.error(f"Error toggling user: {str(e)}")
            flash('An error occurred while updating user status.', 'error')
            return redirect(url_for('manage_users'))

    @app.route('/delete_user/<int:user_id>', methods=['POST'])
    @admin_required
    def delete_user(user_id):
        """Delete user"""
        try:
            user = User.query.get_or_404(user_id)
            if user.username == 'Admin':
                flash('Cannot delete admin user.', 'error')
                return redirect(url_for('manage_users'))

            username = user.username
            db.session.delete(user)
            db.session.commit()

            flash(f'User {username} deleted successfully.', 'success')
            return redirect(url_for('manage_users'))

        except Exception as e:
            db.session.rollback()
            logging.error(f"Error deleting user: {str(e)}")
            flash('An error occurred while deleting user.', 'error')
            return redirect(url_for('manage_users'))

    @app.route('/import_students', methods=['POST'])
    @login_required
    def import_students():
        """Import students from Excel file"""
        try:
            if 'excel_file' not in request.files:
                flash('No file selected.', 'error')
                return redirect(url_for('all_students'))
            
            file = request.files['excel_file']
            if file.filename == '':
                flash('No file selected.', 'error')
                return redirect(url_for('all_students'))
            
            if not file.filename.lower().endswith(('.xlsx', '.xls')):
                flash('Please upload an Excel file (.xlsx or .xls).', 'error')
                return redirect(url_for('all_students'))
            
            # Read Excel file
            import pandas as pd
            try:
                df = pd.read_excel(file)
            except Exception as e:
                flash(f'Error reading Excel file: {str(e)}', 'error')
                return redirect(url_for('all_students'))
            
            # Check required columns
            required_columns = ['Name', 'Email', 'Phone', 'Exam Center', 'Address', 'City', 'State']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                flash(f'Missing required columns: {", ".join(missing_columns)}', 'error')
                return redirect(url_for('all_students'))
            
            # Process each row
            success_count = 0
            error_count = 0
            errors = []
            
            for index, row in df.iterrows():
                try:
                    # Skip empty rows
                    if pd.isna(row['Name']) or pd.isna(row['Email']):
                        continue
                    
                    # Check if email already exists
                    existing_student = Student.query.filter_by(email=str(row['Email']).strip()).first()
                    if existing_student:
                        errors.append(f'Row {index + 2}: Email {row["Email"]} already exists')
                        error_count += 1
                        continue
                    
                    # Create new student
                    student = Student(
                        student_id=Student.generate_student_id(),
                        name=str(row['Name']).strip(),
                        email=str(row['Email']).strip(),
                        phone=str(row['Phone']).strip(),
                        branch=str(row['Exam Center']).strip(),
                        address=str(row['Address']).strip(),
                        city=str(row['City']).strip(),
                        state=str(row['State']).strip(),
                        class_level=str(row.get('Class Level', 'SSLC')).strip() if not pd.isna(row.get('Class Level')) else 'SSLC',
                        payment_status=str(row.get('Payment Status', 'Not Paid')).strip() if not pd.isna(row.get('Payment Status')) else 'Not Paid',
                        amount_paid=float(row.get('Amount Paid', 0)) if not pd.isna(row.get('Amount Paid')) else 0.00,
                        additional_details=str(row.get('Additional Details', '')).strip() if not pd.isna(row.get('Additional Details')) else None,
                        created_by=current_user.id
                    )
                    
                    db.session.add(student)
                    success_count += 1
                    
                except Exception as e:
                    errors.append(f'Row {index + 2}: {str(e)}')
                    error_count += 1
            
            # Commit all successful imports
            if success_count > 0:
                db.session.commit()
                flash(f'Successfully imported {success_count} students!', 'success')
            
            # Report errors if any
            if error_count > 0:
                error_msg = f'{error_count} rows had errors. First 5 errors: ' + '; '.join(errors[:5])
                if len(errors) > 5:
                    error_msg += f' (and {len(errors) - 5} more...)'
                flash(error_msg, 'error')
            
            return redirect(url_for('all_students'))
            
        except Exception as e:
            db.session.rollback()
            logging.error(f"Error importing students: {str(e)}")
            flash('An error occurred while importing students. Please try again.', 'error')
            return redirect(url_for('all_students'))

    @app.route('/download_template')
    @login_required
    def download_template():
        """Download Excel template for importing students"""
        try:
            import pandas as pd
            from io import BytesIO
            
            # Create sample data
            template_data = {
                'Name': ['John Doe', 'Jane Smith'],
                'Email': ['john.doe@example.com', 'jane.smith@example.com'],
                'Phone': ['+1-234-567-8901', '+1-987-654-3210'],
                'Exam Center': ['Mumbai Center', 'Delhi Center'],
                'Address': ['123 Main Street', '456 Oak Avenue'],
                'City': ['Mumbai', 'Delhi'],
                'State': ['Maharashtra', 'Delhi'],
                'Class Level': ['SSLC', '1st PUC'],
                'Payment Status': ['Fully Paid', 'Partially Paid'],
                'Amount Paid': [5000.00, 3000.00],
                'Additional Details': ['Honor student', 'Transfer student']
            }
            
            df = pd.DataFrame(template_data)
            
            # Create Excel file in memory
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Students Template', index=False)
                
                # Get workbook and worksheet
                workbook = writer.book
                worksheet = writer.sheets['Students Template']
                
                # Set column widths
                column_widths = {'A': 20, 'B': 30, 'C': 15, 'D': 20, 'E': 30, 'F': 15, 'G': 15, 'H': 15, 'I': 15, 'J': 15, 'K': 25}
                for col, width in column_widths.items():
                    worksheet.column_dimensions[col].width = width
                
                # Style header row
                from openpyxl.styles import Font, PatternFill
                header_font = Font(bold=True, color='FFFFFF')
                header_fill = PatternFill(start_color='4F46E5', end_color='4F46E5', fill_type='solid')
                
                for cell in worksheet[1]:
                    cell.font = header_font
                    cell.fill = header_fill
            
            output.seek(0)
            
            return send_file(
                output,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                as_attachment=True,
                download_name='student_import_template.xlsx'
            )
            
        except Exception as e:
            logging.error(f"Error creating template: {str(e)}")
            flash('An error occurred while creating the template.', 'error')
            return redirect(url_for('all_students'))

    @app.route('/export_students', methods=['POST'])
    @login_required
    def export_students():
        """Export students to Excel file"""
        try:
            import pandas as pd
            from io import BytesIO
            
            export_type = request.form.get('export_type', 'all')
            
            if export_type == 'selected':
                # Get selected student IDs
                selected_ids = request.form.getlist('selected_students')
                if not selected_ids:
                    flash('No students selected for export.', 'error')
                    return redirect(url_for('all_students'))
                
                # Query selected students
                students = Student.query.filter(Student.id.in_(selected_ids)).all()
            else:
                # Export all students with current filters
                query = Student.query
                
                # Apply any search filters from the form
                search_student_id = request.form.get('student_id', '').strip()
                search_name = request.form.get('name', '').strip()
                search_email = request.form.get('email', '').strip()
                search_phone = request.form.get('phone', '').strip()
                search_branch = request.form.get('search_branch', '').strip()
                search_city = request.form.get('city', '').strip()
                search_state = request.form.get('state', '').strip()
                quick_search = request.form.get('quick_search', '').strip()
                
                # Apply filters if they exist
                if quick_search:
                    query = query.filter(or_(
                        Student.student_id.ilike(f'%{quick_search}%'),
                        Student.name.ilike(f'%{quick_search}%'),
                        Student.email.ilike(f'%{quick_search}%'),
                        Student.phone.ilike(f'%{quick_search}%'),
                        Student.branch.ilike(f'%{quick_search}%'),
                        Student.city.ilike(f'%{quick_search}%'),
                        Student.state.ilike(f'%{quick_search}%')
                    ))
                else:
                    if search_student_id:
                        query = query.filter(Student.student_id.ilike(f'%{search_student_id}%'))
                    if search_name:
                        query = query.filter(Student.name.ilike(f'%{search_name}%'))
                    if search_email:
                        query = query.filter(Student.email.ilike(f'%{search_email}%'))
                    if search_phone:
                        query = query.filter(Student.phone.ilike(f'%{search_phone}%'))
                    if search_branch:
                        query = query.filter(Student.branch.ilike(f'%{search_branch}%'))
                    if search_city:
                        query = query.filter(Student.city.ilike(f'%{search_city}%'))
                    if search_state:
                        query = query.filter(Student.state.ilike(f'%{search_state}%'))
                
                students = query.order_by(Student.created_at.desc()).all()
            
            if not students:
                flash('No students found to export.', 'error')
                return redirect(url_for('all_students'))
            
            # Create export data
            export_data = []
            for student in students:
                failed_subjects = student.get_failed_subjects()
                failed_subjects_str = '; '.join([f"{fs['subject_name']} ({fs['exam_date']})" if fs['exam_date'] else fs['subject_name'] for fs in failed_subjects]) if failed_subjects else ''
                
                export_data.append({
                    'Student ID': student.student_id,
                    'Name': student.name,
                    'Email': student.email,
                    'Phone': student.phone,
                    'Exam Center': student.branch,
                    'Address': student.address,
                    'City': student.city,
                    'State': student.state,
                    'Class Level': student.class_level,
                    'Payment Status': student.payment_status,
                    'Amount Paid': float(student.amount_paid) if student.amount_paid else 0.00,
                    'Failed Subjects Count': student.failed_subjects_count,
                    'Failed Subjects Details': failed_subjects_str,
                    'Additional Details': student.additional_details or '',
                    'Created At': student.created_at.strftime('%Y-%m-%d %H:%M') if student.created_at else '',
                    'Updated At': student.updated_at.strftime('%Y-%m-%d %H:%M') if student.updated_at else ''
                })
            
            # Create DataFrame
            df = pd.DataFrame(export_data)
            
            # Create Excel file in memory
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Students Export', index=False)
                
                # Get workbook and worksheet
                workbook = writer.book
                worksheet = writer.sheets['Students Export']
                
                # Set column widths
                column_widths = {
                    'A': 15, 'B': 25, 'C': 30, 'D': 15, 'E': 20, 'F': 35, 'G': 15, 'H': 15,
                    'I': 15, 'J': 15, 'K': 12, 'L': 8, 'M': 40, 'N': 25, 'O': 20, 'P': 20
                }
                for col, width in column_widths.items():
                    worksheet.column_dimensions[col].width = width
                
                # Style header row
                from openpyxl.styles import Font, PatternFill
                header_font = Font(bold=True, color='FFFFFF')
                header_fill = PatternFill(start_color='4F46E5', end_color='4F46E5', fill_type='solid')
                
                for cell in worksheet[1]:
                    cell.font = header_font
                    cell.fill = header_fill
            
            output.seek(0)
            
            # Generate filename
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'students_export_{export_type}_{timestamp}.xlsx'
            
            return send_file(
                output,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                as_attachment=True,
                download_name=filename
            )
            
        except Exception as e:
            logging.error(f"Error exporting students: {str(e)}")
            flash('An error occurred while exporting students.', 'error')
            return redirect(url_for('all_students'))

    @app.route('/toggle_user_status/<int:user_id>', methods=['POST'])
    @admin_required
    def toggle_user_status(user_id):
        """Toggle user active status"""
        try:
            user = User.query.get_or_404(user_id)
            if user.username == 'Admin':
                flash('Cannot modify admin user.', 'error')
                return redirect(url_for('manage_users'))

            user.active = not user.active
            db.session.commit()

            status = 'activated' if user.active else 'deactivated'
            flash(f'User {user.username} {status} successfully.', 'success')
            return redirect(url_for('manage_users'))

        except Exception as e:
            db.session.rollback()
            logging.error(f"Error toggling user: {str(e)}")
            flash('An error occurred while updating user status.', 'error')
            return redirect(url_for('manage_users'))

    @app.route('/edit_user/<int:user_id>', methods=['POST'])
    @admin_required
    def edit_user(user_id):
        """Edit user information"""
        try:
            user = User.query.get_or_404(user_id)
            if user.username == 'Admin' and user.id != current_user.id:
                flash('Cannot edit admin user.', 'error')
                return redirect(url_for('manage_users'))

            username = request.form.get('username', '').strip()
            first_name = request.form.get('first_name', '').strip()
            last_name = request.form.get('last_name', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            is_admin = request.form.get('is_admin') == 'on'
            active = request.form.get('active') == 'on'

            if not username:
                flash('Username is required.', 'error')
                return redirect(url_for('manage_users'))

            # Check if username is taken by another user
            existing_user = User.query.filter(User.username == username, User.id != user_id).first()
            if existing_user:
                flash('Username already exists.', 'error')
                return redirect(url_for('manage_users'))

            # Update user information
            user.username = username
            user.first_name = first_name if first_name else None
            user.last_name = last_name if last_name else None
            user.email = email if email else None
            user.is_admin = is_admin
            user.active = active

            # Update password if provided
            if password:
                user.set_password(password)

            db.session.commit()
            flash(f'User {username} updated successfully!', 'success')
            return redirect(url_for('manage_users'))

        except Exception as e:
            db.session.rollback()
            logging.error(f"Error editing user: {str(e)}")
            flash('An error occurred while updating user.', 'error')
            return redirect(url_for('manage_users'))

    # Make session permanent
    @app.before_request
    def make_session_permanent():
        session.permanent = True
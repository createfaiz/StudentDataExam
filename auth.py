from functools import wraps
from flask import request, redirect, url_for, flash, render_template, session
from flask_login import current_user

def create_admin_user(db):
    """Create default admin user if it doesn't exist"""
    from models import User
    admin = User.query.filter_by(username='Admin').first()
    if not admin:
        admin = User(
            username='Admin',
            email='admin@studentapp.com',
            first_name='System',
            last_name='Administrator',
            is_admin=True,
            active=True
        )
        admin.set_password('Khan@123')
        db.session.add(admin)
        db.session.commit()
        print("Default admin user created: Admin / Khan@123")

def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('login'))
        if not current_user.is_admin:
            flash('Admin privileges required to access this page.', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def authenticate_user(username, password):
    """Authenticate user with username and password"""
    from models import User
    user = User.query.filter_by(username=username, active=True).first()
    if user and user.check_password(password):
        return user
    return None
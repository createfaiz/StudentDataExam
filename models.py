from datetime import datetime
from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), nullable=True)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(50), nullable=True)
    last_name = db.Column(db.String(50), nullable=True)
    is_admin = db.Column(db.Boolean, default=False)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_full_name(self):
        """Get user's full name"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username


class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(50), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    branch = db.Column(db.String(100), nullable=False)
    additional_details = db.Column(db.Text, nullable=True)
    
    # New fields
    class_level = db.Column(db.String(50), nullable=False, default='SSLC')  # SSLC, 1st PUC, 2nd PUC, Graduation
    payment_status = db.Column(db.String(50), nullable=False, default='Not Paid')  # Fully Paid, Partially Paid, Not Paid
    amount_paid = db.Column(db.Numeric(10, 2), default=0.00)
    failed_subjects_count = db.Column(db.Integer, default=0)  # 0-6
    failed_subjects_details = db.Column(db.Text)  # JSON string storing array of {subject_name, exam_date}
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    @staticmethod
    def generate_student_id():
        """Generate sequential student ID"""
        last_student = Student.query.order_by(Student.id.desc()).first()
        if last_student and last_student.student_id:
            try:
                last_number = int(last_student.student_id.replace('STU', ''))
                return f"STU{last_number + 1:04d}"
            except:
                pass
        return "STU0001"

    @property
    def full_address(self):
        """Get formatted full address"""
        return f"{self.address}, {self.city}, {self.state}"

    def get_failed_subjects(self):
        """Get parsed failed subjects details"""
        if self.failed_subjects_details:
            try:
                import json
                return json.loads(self.failed_subjects_details)
            except:
                return []
        return []
    
    def set_failed_subjects(self, subjects_list):
        """Set failed subjects details as JSON"""
        import json
        self.failed_subjects_details = json.dumps(subjects_list) if subjects_list else None

    def to_dict(self):
        """Convert student to dictionary"""
        return {
            'id': self.id,
            'student_id': self.student_id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'city': self.city,
            'state': self.state,
            'branch': self.branch,
            'additional_details': self.additional_details,
            'class_level': self.class_level,
            'payment_status': self.payment_status,
            'amount_paid': float(self.amount_paid) if self.amount_paid else 0.00,
            'failed_subjects_count': self.failed_subjects_count,
            'failed_subjects': self.get_failed_subjects(),
            'full_address': self.full_address,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else '',
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M') if self.updated_at else ''
        }
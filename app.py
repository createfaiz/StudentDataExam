import os
import logging

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("Environment variables loaded from .env file")
except ImportError:
    print("python-dotenv not available, using system environment variables")

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# create the app
app = Flask(__name__)

# Get configuration from environment variables
database_url = os.environ.get("DATABASE_URL")
session_secret = os.environ.get("SESSION_SECRET")

# Generate a session secret if not provided
if not session_secret:
    import secrets
    session_secret = secrets.token_hex(32)
    print("Generated session secret for development")

app.secret_key = session_secret
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# configure the database
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# Setup login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

# Setup logging
logging.basicConfig(level=logging.DEBUG)

# initialize the app with the extension
db.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    from models import User
    return User.query.get(int(user_id))

with app.app_context():
    # Make sure to import the models here or their tables won't be created
    try:
        import models  # noqa: F401
        db.create_all()
        print("Database tables created successfully")
        
        # Create admin user if it doesn't exist
        from auth import create_admin_user
        create_admin_user(db)
        
        # Import and register routes
        from routes import register_routes
        register_routes(app, db)
        print("Routes registered successfully")
        
    except Exception as e:
        print(f"Error setting up application: {e}")
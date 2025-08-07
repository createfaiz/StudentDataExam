import os
from app import app

# Load environment variables for local development
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # python-dotenv not available, environment variables should be set manually
    pass

if __name__ == '__main__':
    # Get configuration from environment variables
    debug_mode = os.getenv('FLASK_DEBUG', 'True').lower() in ['true', '1', 'yes']
    port = int(os.getenv('FLASK_PORT', 5000))
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    
    print("=" * 50)
    print("Student Management System")
    print("=" * 50)
    print(f"Server starting at: http://{host}:{port}")
    print(f"Debug mode: {debug_mode}")
    print("=" * 50)
    print("System ready for login")
    print("=" * 50)
    
    app.run(debug=debug_mode, host=host, port=port)

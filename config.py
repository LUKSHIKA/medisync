import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'medisync-secret-key-2026-btech-project')
    
    # Database Configuration
    # Options: 'mysql' (strictly MySQL), 'sqlite' (strictly SQLite), or 'auto' (tries MySQL, falls back to SQLite)
    DB_MODE = os.environ.get('MEDISYNC_DB_MODE', 'auto')
    
    # MySQL connection settings
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'medisync')
    
    # SQLite fallback file
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLITE_PATH = os.path.join(BASE_DIR, 'medisync.db')
    
    # Application settings
    APP_NAME = 'MediSync'
    APP_TAGLINE = 'Smart Healthcare Appointment System'
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload

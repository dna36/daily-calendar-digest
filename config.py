import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///app.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Google OAuth
    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '')
    GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET', '')

    # Resend
    RESEND_API_KEY = os.environ.get('RESEND_API_KEY', '')

    # App settings
    MAIL_FROM_EMAIL = os.environ.get('MAIL_FROM_EMAIL', 'noreply@example.com')
    MAIL_FROM_NAME = os.environ.get('MAIL_FROM_NAME', '日程助手')
    DEFAULT_MAIL_TIME = os.environ.get('DEFAULT_MAIL_TIME', '07:00')
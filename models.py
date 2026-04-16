from app import db
from datetime import datetime


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    google_id = db.Column(db.String(255), unique=True)
    name = db.Column(db.String(255))
    picture = db.Column(db.String(500))
    access_token = db.Column(db.Text)
    refresh_token = db.Column(db.Text)
    token_expires_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Mail preferences
    mail_time = db.Column(db.String(5), default='07:00')  # HH:MM format
    is_active = db.Column(db.Boolean, default=True)
    last_mail_sent = db.Column(db.DateTime)

    def __repr__(self):
        return f'<User {self.email}>'


class Calendar(db.Model):
    __tablename__ = 'calendars'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    google_calendar_id = db.Column(db.String(255), nullable=False)
    summary = db.Column(db.String(255))
    primary = db.Column(db.Boolean, default=False)
    is_selected = db.Column(db.Boolean, default=True)
    last_synced = db.Column(db.DateTime)

    user = db.relationship('User', backref='calendars')

    def __repr__(self):
        return f'<Calendar {self.summary}>'


class MailLog(db.Model):
    __tablename__ = 'mail_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)
    event_count = db.Column(db.Integer)
    status = db.Column(db.String(50))  # success, failed
    error_message = db.Column(db.Text)

    user = db.relationship('User', backref='mail_logs')

    def __repr__(self):
        return f'<MailLog {self.id} - {self.status}>'
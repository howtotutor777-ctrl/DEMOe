from datetime import datetime
from database import db
from bcrypt import hashpw, gensalt, checkpw

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationship with trips
    trips = db.relationship('Trip', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def __init__(self, email, password):
        self.email = email
        self.set_password(password)
    
    def set_password(self, password):
        """Hash and set the password"""
        self.password_hash = hashpw(password.encode('utf-8'), gensalt()).decode('utf-8')
    
    def check_password(self, password):
        """Check if provided password matches the hash"""
        return checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def get_trips_count(self):
        """Get the total number of trips for this user"""
        return len(self.trips)
    
    def get_active_trips(self):
        """Get all currently active trips for this user"""
        from datetime import date
        today = date.today()
        return [trip for trip in self.trips if trip.start_date <= today <= trip.end_date]
    
    def get_upcoming_trips(self):
        """Get all upcoming trips for this user"""
        from datetime import date
        today = date.today()
        return [trip for trip in self.trips if trip.start_date > today]
    
    def get_past_trips(self):
        """Get all past trips for this user"""
        from datetime import date
        today = date.today()
        return [trip for trip in self.trips if trip.end_date < today]
    
    def to_dict(self, include_trips=False):
        """Convert user object to dictionary (excluding password_hash)"""
        user_dict = {
            'id': self.id,
            'email': self.email,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'trips_count': self.get_trips_count()
        }
        
        if include_trips:
            user_dict['trips'] = [trip.to_dict() for trip in self.trips]
        
        return user_dict
    
    def __repr__(self):
        return f'<User {self.email}>'

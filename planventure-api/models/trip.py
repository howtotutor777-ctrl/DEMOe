from datetime import datetime
from database import db

class Trip(db.Model):
    __tablename__ = 'trips'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # User relationship
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Trip details
    destination = db.Column(db.String(255), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    
    # Coordinates (latitude and longitude)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    
    # Itinerary as JSON text
    itinerary = db.Column(db.Text, nullable=True)
    
    # Additional trip information
    description = db.Column(db.Text, nullable=True)
    budget = db.Column(db.Float, nullable=True)
    status = db.Column(db.String(50), default='planned')  # planned, active, completed, cancelled
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __init__(self, user_id, destination, start_date, end_date, latitude=None, longitude=None, itinerary=None, description=None, budget=None):
        self.user_id = user_id
        self.destination = destination
        self.start_date = start_date
        self.end_date = end_date
        self.latitude = latitude
        self.longitude = longitude
        self.itinerary = itinerary
        self.description = description
        self.budget = budget
    
    def set_coordinates(self, latitude, longitude):
        """Set the coordinates for the trip destination"""
        self.latitude = latitude
        self.longitude = longitude
    
    def get_coordinates(self):
        """Get the coordinates as a tuple (latitude, longitude)"""
        if self.latitude is not None and self.longitude is not None:
            return (self.latitude, self.longitude)
        return None
    
    def set_itinerary(self, itinerary_data):
        """Set the itinerary (can be a string or will be converted to string)"""
        if isinstance(itinerary_data, str):
            self.itinerary = itinerary_data
        else:
            # If it's a dict or list, convert to JSON string
            import json
            self.itinerary = json.dumps(itinerary_data)
    
    def get_itinerary(self):
        """Get the itinerary as a parsed object (if it's JSON) or as string"""
        if self.itinerary:
            try:
                import json
                return json.loads(self.itinerary)
            except json.JSONDecodeError:
                return self.itinerary
        return None
    
    def get_duration_days(self):
        """Calculate the duration of the trip in days"""
        if self.start_date and self.end_date:
            return (self.end_date - self.start_date).days + 1
        return 0
    
    def is_active(self):
        """Check if the trip is currently active (between start and end dates)"""
        today = datetime.now().date()
        if self.start_date and self.end_date:
            return self.start_date <= today <= self.end_date
        return False
    
    def to_dict(self):
        """Convert trip object to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'destination': self.destination,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'coordinates': {
                'latitude': self.latitude,
                'longitude': self.longitude
            } if self.latitude is not None and self.longitude is not None else None,
            'itinerary': self.get_itinerary(),
            'description': self.description,
            'budget': self.budget,
            'status': self.status,
            'duration_days': self.get_duration_days(),
            'is_active': self.is_active(),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Trip {self.id}: {self.destination} ({self.start_date} to {self.end_date})>'

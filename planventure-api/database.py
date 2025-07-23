"""
Database configuration and initialization for PlanVenture API
"""

from flask_sqlalchemy import SQLAlchemy

# Create the database instance
db = SQLAlchemy()

def init_db(app):
    """Initialize the database with the Flask app"""
    db.init_app(app)
    
    # Import all models to ensure they are registered
    from models.user import User
    from models.trip import Trip
    
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")

def get_db():
    """Get the database instance"""
    return db

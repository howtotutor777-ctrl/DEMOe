#!/usr/bin/env python3
"""
Database initialization script for PlanVenture API

This script creates all database tables defined in the SQLAlchemy models.
Run this script to set up your database before starting the Flask application.

Usage:
    python init_db.py
"""

import os
from flask import Flask
from dotenv import load_dotenv
from database import db

# Load environment variables
load_dotenv()

def create_app():
    """Create a Flask app instance for database initialization"""
    app = Flask(__name__)
    
    # Basic configurations
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///planventure.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    return app

def init_database():
    """Initialize the database and create all tables"""
    app = create_app()
    
    # Initialize SQLAlchemy with the app
    db.init_app(app)
    
    # Import models to register them with SQLAlchemy
    # This ensures the tables are created
    with app.app_context():
        try:
            # Import all models here
            from models.user import User
            from models.trip import Trip
            
            print("Creating database tables...")
            
            # Drop all tables first (for clean slate)
            db.drop_all()
            print("✓ Existing tables dropped")
            
            # Create all tables
            db.create_all()
            
            # Commit the transaction explicitly
            db.session.commit()
            
            print("✓ Database tables created successfully!")
            
            # Verify the creation by inspecting the database
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            table_names = inspector.get_table_names()
            print(f"✓ Tables in database: {table_names}")
            
            print(f"✓ Database location: {app.config['SQLALCHEMY_DATABASE_URI']}")
            
            # Verify tables were created by checking if we can query them
            user_count = User.query.count()
            trip_count = Trip.query.count()
            print(f"✓ Users table verified (current count: {user_count})")
            print(f"✓ Trips table verified (current count: {trip_count})")
            
        except Exception as e:
            print(f"✗ Error creating database tables: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    return True

if __name__ == '__main__':
    print("=" * 50)
    print("PlanVenture API - Database Initialization")
    print("=" * 50)
    
    success = init_database()
    
    if success:
        print("\nDatabase initialization completed successfully!")
        print("You can now start your Flask application with: python app.py")
    else:
        print("\nDatabase initialization failed!")
        print("Please check the error messages above and try again.")
    
    print("=" * 50)

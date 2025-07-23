from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
import os

from database import init_db

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Basic configurations
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///planventure.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')

# Initialize extensions
CORS(app, origins=os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(','))
jwt = JWTManager(app)

# Initialize database
init_db(app)

# Import models after db initialization
from models.user import User
from models.trip import Trip

# Note: Database tables are created by init_db() function

@app.route('/')
def home():
    return jsonify({"message": "Welcome to PlanVenture API"})

@app.route('/health')
def health_check():
    try:
        # Test database connection by counting users
        user_count = User.query.count()
        return jsonify({
            "status": "healthy",
            "database": "connected",
            "users_count": user_count
        })
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "database": "error",
            "error": str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True)

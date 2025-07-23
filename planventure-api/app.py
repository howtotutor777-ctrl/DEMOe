from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
from datetime import timedelta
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

# JWT Configuration
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=30)

# JWT Error Handlers
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({
        'error': 'token_expired',
        'message': 'The token has expired'
    }), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    print(f"Invalid token error: {error}")  # Debug log
    return jsonify({
        'error': 'invalid_token',
        'message': f'Invalid token: {str(error)}'
    }), 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    return jsonify({
        'error': 'authorization_required',
        'message': 'Request does not contain an access token'
    }), 401

# Initialize database
init_db(app)

# Import models after db initialization
from models.user import User
from models.trip import Trip

# Import and register blueprints
from auth_routes import auth_bp
app.register_blueprint(auth_bp)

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

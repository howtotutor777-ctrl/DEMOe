from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
import os
from datetime import datetime

# Local imports
from config import config
from database import init_db, create_tables
from models.user import User

def create_app(config_name=None):
    """Application factory"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    CORS(app)
    jwt = JWTManager(app)
    
    # Initialize database
    db = init_db(app)
    
    # Create tables
    create_tables(app)
    
    # Routes
    @app.route('/')
    def home():
        return jsonify({
            "message": "Welcome to PlanVenture API",
            "version": "1.0.0",
            "status": "running"
        })

    @app.route('/health')
    def health_check():
        try:
            # Test database connection
            db.session.execute('SELECT 1')
            return jsonify({
                "status": "healthy", 
                "database": "connected",
                "timestamp": datetime.utcnow().isoformat()
            })
        except Exception as e:
            return jsonify({
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }), 500

    @app.route('/users', methods=['GET'])
    @jwt_required()
    def get_users():
        """Get all users (protected route)"""
        users = User.query.all()
        return jsonify([user.to_dict() for user in users])

    @app.route('/users/<int:user_id>', methods=['GET'])
    @jwt_required()
    def get_user(user_id):
        """Get specific user"""
        user = User.query.get_or_404(user_id)
        return jsonify(user.to_dict())

    @app.route('/auth/register', methods=['POST'])
    def register():
        """Register new user"""
        try:
            data = request.get_json()
            
            # Validate required fields
            if not data or not data.get('email') or not data.get('password'):
                return jsonify({'error': 'Email and password are required'}), 400
            
            # Create user
            user = User.create_user(
                email=data['email'],
                password=data['password'],
                first_name=data.get('first_name'),
                last_name=data.get('last_name'),
                username=data.get('username')
            )
            
            # Create access token
            access_token = create_access_token(identity=user.id)
            
            return jsonify({
                'message': 'User created successfully',
                'user': user.to_dict(),
                'access_token': access_token
            }), 201
            
        except ValueError as e:
            return jsonify({'error': str(e)}), 400
        except Exception as e:
            return jsonify({'error': 'Internal server error'}), 500

    @app.route('/auth/login', methods=['POST'])
    def login():
        """User login"""
        try:
            data = request.get_json()
            
            if not data or not data.get('email') or not data.get('password'):
                return jsonify({'error': 'Email and password are required'}), 400
            
            user = User.find_by_email(data['email'])
            
            if user and user.check_password(data['password']):
                if not user.is_active:
                    return jsonify({'error': 'Account is deactivated'}), 403
                
                # Update last login
                user.update_last_login()
                
                # Create access token
                access_token = create_access_token(identity=user.id)
                
                return jsonify({
                    'message': 'Login successful',
                    'user': user.to_dict(),
                    'access_token': access_token
                })
            else:
                return jsonify({'error': 'Invalid credentials'}), 401
                
        except Exception as e:
            return jsonify({'error': 'Internal server error'}), 500

    @app.route('/auth/me', methods=['GET'])
    @jwt_required()
    def get_current_user():
        """Get current user info"""
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify(user.to_dict())

    return app

# Create app instance
app = create_app()

if __name__ == '__main__':
    app.run(debug=True)

"""
Authentication routes for PlanVenture API
Handles user registration, login, token refresh, and logout
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from email_validator import validate_email, EmailNotValidError
from database import db
from models.user import User
from auth_utils import generate_tokens, create_token_response, refresh_access_token, get_current_user

# Create blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user
    
    Expected JSON:
    {
        "email": "user@example.com",
        "password": "secure_password"
    }
    """
    try:
        data = request.get_json()
        
        # Validate input data
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({
                'error': 'missing_fields',
                'message': 'Email and password are required'
            }), 400
        
        email = data['email'].lower().strip()
        password = data['password']
        
        # Validate email format
        try:
            validate_email(email)
        except EmailNotValidError:
            return jsonify({
                'error': 'invalid_email',
                'message': 'Please provide a valid email address'
            }), 400
        
        # Validate password strength
        if len(password) < 6:
            return jsonify({
                'error': 'weak_password',
                'message': 'Password must be at least 6 characters long'
            }), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({
                'error': 'user_exists',
                'message': 'User with this email already exists'
            }), 409
        
        # Create new user
        user = User(email=email, password=password)
        db.session.add(user)
        db.session.commit()
        
        # Generate tokens and return response
        response = create_token_response(user)
        
        return jsonify(response), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': 'registration_failed',
            'message': 'Registration failed. Please try again.'
        }), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login user and return JWT tokens
    
    Expected JSON:
    {
        "email": "user@example.com",
        "password": "secure_password"
    }
    """
    try:
        data = request.get_json()
        
        # Validate input data
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({
                'error': 'missing_credentials',
                'message': 'Email and password are required'
            }), 400
        
        email = data['email'].lower().strip()
        password = data['password']
        
        # Find user by email
        user = User.query.filter_by(email=email).first()
        
        # Verify user exists and password is correct
        if not user or not user.check_password(password):
            return jsonify({
                'error': 'invalid_credentials',
                'message': 'Invalid email or password'
            }), 401
        
        # Generate tokens and return response
        response = create_token_response(user)
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({
            'error': 'login_failed',
            'message': 'Login failed. Please try again.'
        }), 500

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """
    Refresh access token using refresh token
    """
    try:
        new_tokens = refresh_access_token()
        
        if not new_tokens:
            return jsonify({
                'error': 'refresh_failed',
                'message': 'Could not refresh token'
            }), 401
        
        return jsonify({
            'message': 'Token refreshed successfully',
            **new_tokens
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': 'refresh_failed',
            'message': 'Token refresh failed'
        }), 500

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """
    Get current user profile
    """
    try:
        user = get_current_user()
        
        if not user:
            return jsonify({
                'error': 'user_not_found',
                'message': 'User not found'
            }), 404
        
        return jsonify({
            'user': user.to_dict(include_trips=True)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': 'profile_failed',
            'message': 'Could not retrieve profile'
        }), 500

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """
    Update current user profile
    
    Expected JSON:
    {
        "email": "new_email@example.com"  // optional
    }
    """
    try:
        user = get_current_user()
        
        if not user:
            return jsonify({
                'error': 'user_not_found',
                'message': 'User not found'
            }), 404
        
        data = request.get_json()
        
        # Update email if provided
        if data and data.get('email'):
            new_email = data['email'].lower().strip()
            
            # Validate email format
            try:
                validate_email(new_email)
            except EmailNotValidError:
                return jsonify({
                    'error': 'invalid_email',
                    'message': 'Please provide a valid email address'
                }), 400
            
            # Check if email is already taken
            existing_user = User.query.filter_by(email=new_email).first()
            if existing_user and existing_user.id != user.id:
                return jsonify({
                    'error': 'email_taken',
                    'message': 'Email is already taken'
                }), 409
            
            user.email = new_email
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': 'update_failed',
            'message': 'Profile update failed'
        }), 500

@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """
    Change user password
    
    Expected JSON:
    {
        "current_password": "old_password",
        "new_password": "new_secure_password"
    }
    """
    try:
        user = get_current_user()
        
        if not user:
            return jsonify({
                'error': 'user_not_found',
                'message': 'User not found'
            }), 404
        
        data = request.get_json()
        
        if not data or not data.get('current_password') or not data.get('new_password'):
            return jsonify({
                'error': 'missing_fields',
                'message': 'Current password and new password are required'
            }), 400
        
        current_password = data['current_password']
        new_password = data['new_password']
        
        # Verify current password
        if not user.check_password(current_password):
            return jsonify({
                'error': 'invalid_password',
                'message': 'Current password is incorrect'
            }), 401
        
        # Validate new password
        if len(new_password) < 6:
            return jsonify({
                'error': 'weak_password',
                'message': 'New password must be at least 6 characters long'
            }), 400
        
        # Update password
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({
            'message': 'Password changed successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': 'password_change_failed',
            'message': 'Password change failed'
        }), 500

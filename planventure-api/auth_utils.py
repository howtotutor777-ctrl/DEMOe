"""
JWT Token utilities for PlanVenture API
Handles token generation, validation, and user authentication
"""

from datetime import datetime, timedelta
from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt_identity, jwt_required
from flask import current_app
from models.user import User

def generate_tokens(user):
    """
    Generate access and refresh tokens for a user
    
    Args:
        user: User model instance
        
    Returns:
        dict: Contains access_token, refresh_token, and expires_in
    """
    # Create access token (expires in 1 hour)
    access_token = create_access_token(
        identity=str(user.id),  # Convert to string
        expires_delta=timedelta(hours=1)
    )
    
    # Create refresh token (expires in 30 days)
    refresh_token = create_refresh_token(
        identity=str(user.id),  # Convert to string
        expires_delta=timedelta(days=30)
    )
    
    return {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'token_type': 'Bearer',
        'expires_in': 3600  # 1 hour in seconds
    }

def get_current_user():
    """
    Get the current authenticated user from JWT token
    
    Returns:
        User: Current user model instance or None
    """
    try:
        current_user_id = get_jwt_identity()
        if current_user_id:
            return User.query.get(int(current_user_id))  # Convert back to int
        return None
    except Exception:
        return None

def verify_token_user(user_id):
    """
    Verify that the current token belongs to the specified user
    
    Args:
        user_id: ID of the user to verify
        
    Returns:
        bool: True if token belongs to the user, False otherwise
    """
    current_user_id = get_jwt_identity()
    return current_user_id == str(user_id)  # Compare as strings

def refresh_access_token():
    """
    Generate a new access token using the refresh token
    
    Returns:
        dict: Contains new access_token and expires_in
    """
    current_user_id = get_jwt_identity()
    user = User.query.get(int(current_user_id))  # Convert to int
    
    if not user:
        return None
    
    # Create new access token
    access_token = create_access_token(
        identity=user.id,
        expires_delta=timedelta(hours=1)
    )
    
    return {
        'access_token': access_token,
        'token_type': 'Bearer',
        'expires_in': 3600
    }

def create_token_response(user):
    """
    Create a complete token response with user information
    
    Args:
        user: User model instance
        
    Returns:
        dict: Complete authentication response
    """
    tokens = generate_tokens(user)
    
    return {
        'message': 'Authentication successful',
        'user': user.to_dict(),
        **tokens
    }

# Decorator for routes that require authentication
def auth_required(f):
    """
    Decorator to require authentication for routes
    Usage: @auth_required
    """
    from functools import wraps
    
    @wraps(f)
    @jwt_required()
    def decorated_function(*args, **kwargs):
        return f(*args, **kwargs)
    
    return decorated_function

# Decorator for optional authentication
def auth_optional(f):
    """
    Decorator for routes where authentication is optional
    Usage: @auth_optional
    """
    from functools import wraps
    
    @wraps(f)
    @jwt_required(optional=True)
    def decorated_function(*args, **kwargs):
        return f(*args, **kwargs)
    
    return decorated_function

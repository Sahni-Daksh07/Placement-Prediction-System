from functools import wraps
from datetime import datetime
from flask import session, redirect, url_for, flash, request, abort
from backend.models import db, User


def login_user_session(user):
    """Initializes user session after successful authentication."""
    session.clear()
    session['user_id'] = user.id
    session['user_email'] = user.email
    session['user_role'] = user.role
    session['logged_in_at'] = datetime.utcnow().isoformat()
    session.permanent = True

    # Update last login timestamp
    user.last_login = datetime.utcnow()
    db.session.commit()


def logout_user_session():
    """Clears user session."""
    session.clear()


def get_current_user():
    """Retrieves the currently authenticated user from session."""
    user_id = session.get('user_id')
    if not user_id:
        return None
    return User.query.get(user_id)


def login_required(f):
    """Decorator ensuring user is authenticated."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        
        user = get_current_user()
        if not user or not user.is_active:
            logout_user_session()
            flash('Your account is deactivated or no longer exists. Please contact the administrator.', 'danger')
            return redirect(url_for('auth.login'))
            
        return f(*args, **kwargs)
    return decorated_function


def student_required(f):
    """Decorator ensuring current user is an active student."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in as a student to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        
        user = get_current_user()
        if not user or not user.is_active:
            logout_user_session()
            flash('Account inactive. Please log in again.', 'danger')
            return redirect(url_for('auth.login'))

        if user.role != 'student':
            flash('Access restricted to students.', 'danger')
            abort(403)

        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """Decorator ensuring current user is an active administrator."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Administrator authentication required.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        
        user = get_current_user()
        if not user or not user.is_active:
            logout_user_session()
            flash('Admin account inactive. Please log in again.', 'danger')
            return redirect(url_for('auth.login'))

        if user.role != 'admin':
            flash('Access denied. Administrator privileges required.', 'danger')
            abort(403)

        return f(*args, **kwargs)
    return decorated_function

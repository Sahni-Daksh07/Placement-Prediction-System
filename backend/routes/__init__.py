"""
Flask Blueprints Registry
"""
from backend.routes.auth_routes import auth_bp
from backend.routes.public_routes import public_bp
from backend.routes.student_routes import student_bp
from backend.routes.admin_routes import admin_bp
from backend.routes.report_routes import report_bp

__all__ = [
    'auth_bp',
    'public_bp',
    'student_bp',
    'admin_bp',
    'report_bp'
]

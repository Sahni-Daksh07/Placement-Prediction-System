from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_migrate import Migrate

db = SQLAlchemy()
bcrypt = Bcrypt()
migrate = Migrate()

# Import models to ensure they are registered with SQLAlchemy
from backend.models.user import User, StudentProfile, ContactMessage, AuditLog
from backend.models.academic import (
    AcademicRecord,
    Skill,
    StudentSkill,
    Certification,
    Internship,
    Project,
    Resume
)
from backend.models.company import (
    Company,
    CompanyEligibilityCriteria,
    CompanyRequiredSkill
)
from backend.models.prediction import Prediction, Notification

__all__ = [
    'db',
    'bcrypt',
    'migrate',
    'User',
    'StudentProfile',
    'ContactMessage',
    'AuditLog',
    'AcademicRecord',
    'Skill',
    'StudentSkill',
    'Certification',
    'Internship',
    'Project',
    'Resume',
    'Company',
    'CompanyEligibilityCriteria',
    'CompanyRequiredSkill',
    'Prediction',
    'Notification'
]

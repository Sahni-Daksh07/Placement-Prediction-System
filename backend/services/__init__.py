"""
Backend Services Module for Placement Prediction System
"""
from backend.services.auth_service import (
    login_required,
    student_required,
    admin_required,
    login_user_session,
    logout_user_session,
    get_current_user
)
from backend.services.prediction_service import (
    generate_student_prediction,
    get_latest_prediction
)
from backend.services.eligibility_service import (
    evaluate_company_eligibility,
    get_all_companies_eligibility
)
from backend.services.skill_gap_service import (
    analyze_skill_gaps,
    get_recommended_courses_and_certifications
)
from backend.services.recommendation_service import (
    get_company_recommendations
)
from backend.services.upload_service import (
    save_student_resume,
    delete_student_resume,
    get_student_resume_path
)
from backend.services.audit_service import (
    log_action
)

__all__ = [
    'login_required',
    'student_required',
    'admin_required',
    'login_user_session',
    'logout_user_session',
    'get_current_user',
    'generate_student_prediction',
    'get_latest_prediction',
    'evaluate_company_eligibility',
    'get_all_companies_eligibility',
    'analyze_skill_gaps',
    'get_recommended_courses_and_certifications',
    'get_company_recommendations',
    'save_student_resume',
    'delete_student_resume',
    'get_student_resume_path',
    'log_action'
]

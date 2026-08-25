from flask import Blueprint

company_bp = Blueprint('company', __name__, url_prefix='/api/company')

from app.company import routes

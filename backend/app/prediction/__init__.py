from flask import Blueprint

prediction_bp = Blueprint('prediction', __name__, url_prefix='/api/prediction')

from app.prediction import routes

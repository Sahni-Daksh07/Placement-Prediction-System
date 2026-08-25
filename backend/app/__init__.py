import os
from dotenv import load_dotenv
from flask import Flask
from flask_restx import Api

from config import config
from app.extensions import db, migrate, jwt, bcrypt, cors
from app.auth import auth_bp
from app.student import student_bp
from app.prediction import prediction_bp
from app.company import company_bp
from app.admin import admin_bp


def create_app(config_name='default'):
    # 1. Create the Flask app instance
    app = Flask(__name__)

    # 2. Load config from config.py using the config_name parameter
    app.config.from_object(config[config_name])

    # 3. Load .env file using python-dotenv if it exists
    load_dotenv()

    # 4. Call db.init_app(app)
    db.init_app(app)

    # 5. Call migrate.init_app(app, db)
    migrate.init_app(app, db)

    # 6. Call jwt.init_app(app)
    jwt.init_app(app)

    # 7. Call bcrypt.init_app(app)
    bcrypt.init_app(app)

    # 8. Call cors.init_app(app, resources={r"/api/*": {"origins": "*"}})
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # 9. Register Flask-RESTX Api on the app
    api = Api(
        app,
        title='Placement Prediction System API',
        version='1.0',
        doc='/api/docs',
        prefix='/api'
    )

    # 10. Register each blueprint (auth, student, prediction, company, admin)
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(company_bp)
    app.register_blueprint(admin_bp)

    # 11. Create upload folder if it does not exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # 12. Add a health check route
    @app.route('/api/health')
    def health():
        return {'status': 'ok', 'message': 'Placement Prediction System is running'}, 200

    # 13. Return the app
    return app

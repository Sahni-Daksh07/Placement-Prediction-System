import os
import sys
from flask import Flask
from flask_wtf.csrf import CSRFProtect
from config import config_by_name
from backend.models import db, bcrypt, migrate, User, Notification

csrf = CSRFProtect()


def create_app(config_name=None):
    """
    Application factory for the Placement Prediction System.
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    base_dir = os.path.abspath(os.path.dirname(__file__))
    
    app = Flask(
        __name__,
        template_folder=os.path.join(base_dir, 'frontend', 'templates'),
        static_folder=os.path.join(base_dir, 'frontend', 'static')
    )

    # Load configuration
    app_config = config_by_name.get(config_name, config_by_name['default'])
    app.config.from_object(app_config)

    # Ensure upload directory exists
    os.makedirs(app.config.get('UPLOAD_FOLDER'), exist_ok=True)
    os.makedirs(os.path.join(base_dir, 'instance'), exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    bcrypt.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # Register blueprints
    from backend.routes import auth_bp, public_bp, student_bp, admin_bp, report_bp
    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(report_bp)

    # Global context processors for template rendering
    @app.context_processor
    def inject_global_data():
        from flask import session
        user_id = session.get('user_id')
        user_notifs = []
        if user_id:
            user_notifs = Notification.query.filter_by(user_id=user_id, is_read=False).order_by(Notification.created_at.desc()).limit(5).all()
        return {
            'current_user_notifs': user_notifs
        }

    # Register CLI Commands
    @app.cli.command("init-db")
    def init_db_command():
        """Creates database schema tables."""
        db.create_all()
        print("Database schema initialized successfully!")

    @app.cli.command("seed")
    def seed_command():
        """Seeds initial data (Admin, students, companies, skills)."""
        from seed import seed_all
        seed_all()
        print("Database seeded successfully!")

    @app.cli.command("train-model")
    def train_model_command():
        """Trains the ML placement prediction ensemble model."""
        from ml_training.train_model import train_and_export_model
        dataset_file = os.path.join(base_dir, 'ml_training', 'dataset.csv')
        model_file = os.path.join(base_dir, 'ml_training', 'placement_model.joblib')
        metadata_file = os.path.join(base_dir, 'ml_training', 'model_metadata.json')
        train_and_export_model(dataset_file, model_file, metadata_file)
        print("Model trained and exported successfully!")

    return app


app = create_app()

if __name__ == '__main__':
    # Handle direct script CLI arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg == 'seed':
            with app.app_context():
                db.create_all()
                from seed import seed_all
                seed_all()
            sys.exit(0)
        elif arg in ['train', 'train-model']:
            with app.app_context():
                from ml_training.train_model import train_and_export_model
                base_dir = os.path.abspath(os.path.dirname(__file__))
                train_and_export_model(
                    os.path.join(base_dir, 'ml_training', 'dataset.csv'),
                    os.path.join(base_dir, 'ml_training', 'placement_model.joblib'),
                    os.path.join(base_dir, 'ml_training', 'model_metadata.json')
                )
            sys.exit(0)
        elif arg in ['init-db', 'create-db']:
            with app.app_context():
                db.create_all()
                print("Database tables created successfully!")
            sys.exit(0)

    # Start development server
    port = int(os.environ.get('PORT', 5000))
    print(f"Starting Placement Prediction System on http://127.0.0.1:{port} ...")
    app.run(host='0.0.0.0', port=port, debug=True)

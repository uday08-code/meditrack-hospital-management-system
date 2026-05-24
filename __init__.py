import os
from flask import Flask

from config import config_by_name
from extensions import db, login_manager


def create_app(config_name=None):
    config_name = config_name or os.environ.get("FLASK_ENV", "development")
    instance_path = os.path.join(os.path.dirname(__file__), "instance")
    app = Flask(__name__, instance_path=instance_path)
    app.config.from_object(config_by_name[config_name])
    app.config["UPLOAD_FOLDER"] = os.path.join(app.instance_path, "uploads")
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # CSRF (Flask-WTF)
    from flask_wtf.csrf import CSRFProtect
    csrf = CSRFProtect(app)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "info"
    from models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register blueprints
    from routes.auth_routes import auth_bp
    from routes.admin_routes import admin_bp
    from routes.staff_routes import staff_bp
    from routes.patient_routes import patient_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(staff_bp, url_prefix="/staff")
    app.register_blueprint(patient_bp, url_prefix="/patient")

    @app.route("/")
    def index():
        from flask import redirect, url_for
        from flask_login import current_user
        if current_user.is_authenticated:
            if current_user.is_admin():
                return redirect(url_for("admin.dashboard"))
            if current_user.is_staff():
                return redirect(url_for("staff.dashboard"))
            if current_user.is_patient():
                return redirect(url_for("patient.dashboard"))
            return redirect(url_for("auth.login"))
        return redirect(url_for("auth.login"))

    from utils.helpers import format_appointment_status
    app.jinja_env.filters["format_status"] = format_appointment_status

    from routes import register_error_handlers
    register_error_handlers(app)

    with app.app_context():
        db.create_all()
        from models import User
        # dummy admin
        if not User.query.filter_by(email="admin@example.com").first():
            admin = User(email="admin@example.com", role="admin")
            admin.set_password("user@123")
            db.session.add(admin)
            db.session.commit()
        
        # dummy staff (user + Staff profile) + hospital for appointment booking
        from models import Hospital, Staff
        hospital = Hospital.query.filter_by(is_active=True).first()
        if not hospital:
            hospital = Hospital(name="City General Hospital", address="123 Main St", is_active=True)
            db.session.add(hospital)
            db.session.commit()
        if not User.query.filter_by(email="staff@example.com").first():
            staff_user = User(email="staff@example.com", role="staff")
            staff_user.set_password("user@123")
            db.session.add(staff_user)
            db.session.commit()
            staff_profile = Staff(
                name="Dr. Jane Smith",
                designation="Cardiologist",
                user_id=staff_user.id,
                hospital_id=hospital.id,
                staff_type="doctor",
                is_active=True,
            )
            db.session.add(staff_profile)
            db.session.commit()

        # dummy patient (user + linked Patient profile)
        if not User.query.filter_by(email="patient@example.com").first():
            from models import Patient
            patient_user = User(email="patient@example.com", role="patient")
            patient_user.set_password("user@123")
            db.session.add(patient_user)
            db.session.commit()
            patient_profile = Patient(name="Test Patient", user_id=patient_user.id)
            db.session.add(patient_profile)
            db.session.commit()

    return app

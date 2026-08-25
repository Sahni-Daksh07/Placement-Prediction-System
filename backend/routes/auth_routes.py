from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from backend.models import db, User, StudentProfile, AcademicRecord, Notification
from backend.forms import RegistrationForm, LoginForm
from backend.services.auth_service import login_user_session, logout_user_session, get_current_user

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Handles new student account registration."""
    if session.get('user_id'):
        user = get_current_user()
        if user:
            return redirect(url_for('admin.dashboard' if user.is_admin else 'student.dashboard'))

    form = RegistrationForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        
        # Check if email is already registered
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('This email address is already registered. Please log in or use a different email.', 'danger')
            return render_template('auth/register.html', form=form)

        try:
            # Create User instance
            user = User(
                email=email,
                role='student',
                is_active=True
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.flush()  # Generate user.id

            # Create StudentProfile instance
            profile = StudentProfile(
                user_id=user.id,
                full_name=form.full_name.data.strip(),
                branch=form.branch.data,
                semester=form.semester.data
            )
            db.session.add(profile)

            # Initialize baseline AcademicRecord
            academic = AcademicRecord(
                user_id=user.id,
                cgpa=0.0,
                backlogs=0,
                attendance=75.0,
                aptitude_score=50.0
            )
            db.session.add(academic)

            # Welcome notification
            welcome_notif = Notification(
                user_id=user.id,
                title="Welcome to Placement Prediction System!",
                message="Please complete your academic record, add your skills, and upload your resume to generate your placement prediction.",
                type="info",
                link="/student/profile"
            )
            db.session.add(welcome_notif)

            db.session.commit()
            
            # Log the student in automatically
            login_user_session(user)
            flash('Account created successfully! Welcome to your student dashboard.', 'success')
            return redirect(url_for('student.dashboard'))

        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred during registration: {str(e)}', 'danger')

    return render_template('auth/register.html', form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handles authentication for both Students and Administrators."""
    if session.get('user_id'):
        user = get_current_user()
        if user:
            return redirect(url_for('admin.dashboard' if user.is_admin else 'student.dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        password = form.password.data

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            if not user.is_active:
                flash('Your account has been deactivated by an administrator. Please contact placement cell.', 'danger')
                return render_template('auth/login.html', form=form)

            login_user_session(user)
            flash(f'Welcome back, {user.profile.full_name if user.profile else user.email}!', 'success')

            # Handle next redirect safely
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/'):
                return redirect(next_page)

            if user.is_admin:
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('student.dashboard'))
        else:
            flash('Invalid email address or password. Please try again.', 'danger')

    return render_template('auth/login.html', form=form)


@auth_bp.route('/logout')
def logout():
    """Logs out the active user."""
    logout_user_session()
    flash('You have been safely logged out.', 'info')
    return redirect(url_for('public.index'))

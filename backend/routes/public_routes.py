from flask import Blueprint, render_template, flash, redirect, url_for, request
from backend.models import db, ContactMessage, Company, StudentProfile, Prediction
from backend.forms import ContactForm

public_bp = Blueprint('public', __name__)


@public_bp.route('/')
def index():
    """Public landing page showcasing platform capabilities and placement stats."""
    # Fetch live stats for public counters
    total_companies = Company.query.filter_by(is_active=True).count()
    total_students = StudentProfile.query.count()
    total_predictions = Prediction.query.count()
    
    # Sample active recruiters
    featured_companies = Company.query.filter_by(is_active=True).limit(6).all()

    return render_template(
        'public/index.html',
        total_companies=total_companies,
        total_students=total_students,
        total_predictions=total_predictions,
        featured_companies=featured_companies
    )


@public_bp.route('/about')
def about():
    """About page detailing ML architecture, IEEE SRS standards, and system purpose."""
    return render_template('public/about.html')


@public_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact page allowing students and recruiters to submit inquiries to administration."""
    form = ContactForm()
    if form.validate_on_submit():
        try:
            msg = ContactMessage(
                name=form.name.data.strip(),
                email=form.email.data.strip().lower(),
                subject=form.subject.data.strip(),
                message=form.message.data.strip()
            )
            db.session.add(msg)
            db.session.commit()
            flash('Thank you! Your message has been sent to the placement coordinator.', 'success')
            return redirect(url_for('public.contact'))
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred: {str(e)}', 'danger')

    return render_template('public/contact.html', form=form)


# Error Handlers
@public_bp.app_errorhandler(403)
def forbidden_error(error):
    return render_template('errors/403.html'), 403


@public_bp.app_errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404


@public_bp.app_errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('errors/500.html'), 500

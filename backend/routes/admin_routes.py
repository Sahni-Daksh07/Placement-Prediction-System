import json
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file, jsonify, abort
from backend.models import (
    db,
    User,
    StudentProfile,
    AcademicRecord,
    Skill,
    Company,
    CompanyEligibilityCriteria,
    CompanyRequiredSkill,
    Prediction,
    ContactMessage,
    AuditLog,
    Resume
)
from backend.forms import CompanyForm
from backend.services.auth_service import admin_required, get_current_user
from backend.services.audit_service import log_action
from backend.services.eligibility_service import get_all_companies_eligibility
from backend.services.upload_service import get_student_resume_path

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Administrator main dashboard with analytics, KPIs, Chart.js visuals, and recent logs."""
    current_admin = get_current_user()

    # Calculate Key KPIs
    total_students = User.query.filter_by(role='student').count()
    active_students = User.query.filter_by(role='student', is_active=True).count()
    total_companies = Company.query.count()
    active_companies = Company.query.filter_by(is_active=True).count()
    total_predictions = Prediction.query.count()

    # Completed Profiles Count (>= 80% completion)
    students = User.query.filter_by(role='student').all()
    completed_profiles_count = sum(1 for s in students if s.profile and s.profile.calculate_completion_percentage() >= 75)

    # Average Prediction Probability
    all_predictions = Prediction.query.all()
    avg_probability = round(sum(p.probability for p in all_predictions) / len(all_predictions), 1) if all_predictions else 0.0

    # Chart Data: Students by Branch
    branch_counts = {}
    for s in students:
        if s.profile and s.profile.branch:
            branch = s.profile.branch
            branch_counts[branch] = branch_counts.get(branch, 0) + 1

    # Chart Data: Students by Readiness Level
    readiness_counts = {'Low': 0, 'Moderate': 0, 'High': 0, 'Excellent': 0}
    for p in all_predictions:
        if p.readiness_level in readiness_counts:
            readiness_counts[p.readiness_level] += 1

    # Most demanded skills vs Missing skills
    required_skills_stats = {}
    for crs in CompanyRequiredSkill.query.all():
        sk_name = crs.skill.name
        required_skills_stats[sk_name] = required_skills_stats.get(sk_name, 0) + 1
    
    top_demanded_skills = sorted(required_skills_stats.items(), key=lambda x: x[1], reverse=True)[:6]

    # Recent Registrations
    recent_students = User.query.filter_by(role='student').order_by(User.created_at.desc()).limit(8).all()
    
    # Recent Predictions
    recent_predictions = Prediction.query.order_by(Prediction.created_at.desc()).limit(8).all()

    # Unread messages
    unread_messages_count = ContactMessage.query.filter_by(is_read=False).count()

    return render_template(
        'admin/dashboard.html',
        total_students=total_students,
        active_students=active_students,
        total_companies=total_companies,
        active_companies=active_companies,
        total_predictions=total_predictions,
        completed_profiles_count=completed_profiles_count,
        avg_probability=avg_probability,
        branch_labels=list(branch_counts.keys()),
        branch_values=list(branch_counts.values()),
        readiness_labels=list(readiness_counts.keys()),
        readiness_values=list(readiness_counts.values()),
        top_skills_labels=[k for k, v in top_demanded_skills],
        top_skills_values=[v for k, v in top_demanded_skills],
        recent_students=recent_students,
        recent_predictions=recent_predictions,
        unread_messages_count=unread_messages_count
    )


@admin_bp.route('/students')
@admin_required
def students():
    """Student directory with multi-criteria filtering, search, and pagination."""
    search_query = request.args.get('q', '').strip()
    branch_filter = request.args.get('branch', '')
    semester_filter = request.args.get('semester', type=int)
    status_filter = request.args.get('status', '')
    page = request.args.get('page', 1, type=int)
    per_page = 15

    query = User.query.filter_by(role='student').join(StudentProfile, isouter=True).join(AcademicRecord, isouter=True)

    if search_query:
        query = query.filter(
            db.or_(
                User.email.ilike(f'%{search_query}%'),
                StudentProfile.full_name.ilike(f'%{search_query}%'),
                StudentProfile.phone.ilike(f'%{search_query}%')
            )
        )

    if branch_filter:
        query = query.filter(StudentProfile.branch == branch_filter)

    if semester_filter:
        query = query.filter(StudentProfile.semester == semester_filter)

    if status_filter == 'active':
        query = query.filter(User.is_active == True)
    elif status_filter == 'inactive':
        query = query.filter(User.is_active == False)

    pagination = query.order_by(User.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    students_list = pagination.items

    # List of unique branches for filter dropdown
    branches = [
        'Computer Science',
        'Information Technology',
        'Electronics and Communication',
        'Electrical Engineering',
        'Mechanical Engineering',
        'Civil Engineering',
        'Artificial Intelligence & Data Science'
    ]

    return render_template(
        'admin/students.html',
        students=students_list,
        pagination=pagination,
        search_query=search_query,
        branch_filter=branch_filter,
        semester_filter=semester_filter,
        status_filter=status_filter,
        branches=branches
    )


@admin_bp.route('/students/<int:student_id>')
@admin_required
def student_detail(student_id):
    """Detailed profile view for an individual student."""
    student_user = User.query.filter_by(id=student_id, role='student').first_or_404()
    profile = student_user.profile
    academic = student_user.academic_record
    skills = student_user.skills.all()
    certifications = student_user.certifications.all()
    internships = student_user.internships.all()
    projects = student_user.projects.all()
    predictions = student_user.predictions.all()
    
    # Check eligibility for all active companies
    eligible_comps, ineligible_comps, _ = get_all_companies_eligibility(student_user)

    return render_template(
        'admin/student_detail.html',
        student=student_user,
        profile=profile,
        academic=academic,
        skills=skills,
        certifications=certifications,
        internships=internships,
        projects=projects,
        predictions=predictions,
        eligible_comps=eligible_comps,
        ineligible_comps=ineligible_comps
    )


@admin_bp.route('/students/<int:student_id>/toggle-status', methods=['POST'])
@admin_required
def toggle_student_status(student_id):
    """Activates or deactivates a student account."""
    admin_user = get_current_user()
    student_user = User.query.filter_by(id=student_id, role='student').first_or_404()

    student_user.is_active = not student_user.is_active
    db.session.commit()

    action = "Activated" if student_user.is_active else "Deactivated"
    log_action(
        admin_user=admin_user,
        action_type="STATUS_CHANGE",
        entity_name="Student",
        entity_id=student_user.id,
        description=f"{action} student account {student_user.email}."
    )

    flash(f"Student account {student_user.email} has been {action.lower()}.", 'success')
    return redirect(request.referrer or url_for('admin.students'))


@admin_bp.route('/students/<int:student_id>/delete', methods=['POST'])
@admin_required
def delete_student(student_id):
    """Permanently deletes a student account."""
    admin_user = get_current_user()
    student_user = User.query.filter_by(id=student_id, role='student').first_or_404()
    email = student_user.email

    db.session.delete(student_user)
    db.session.commit()

    log_action(
        admin_user=admin_user,
        action_type="DELETE",
        entity_name="Student",
        entity_id=student_id,
        description=f"Deleted student account {email} and associated records."
    )

    flash(f"Student {email} deleted successfully.", 'info')
    return redirect(url_for('admin.students'))


@admin_bp.route('/students/<int:student_id>/resume/download')
@admin_required
def download_student_resume(student_id):
    """Admin endpoint to view/download any student's resume."""
    admin_user = get_current_user()
    target_resume, error = get_student_resume_path(admin_user, student_id)
    if error:
        flash(error, 'danger')
        return redirect(url_for('admin.student_detail', student_id=student_id))

    return send_file(
        target_resume.file_path,
        as_attachment=True,
        download_name=target_resume.original_name,
        mimetype='application/pdf'
    )


@admin_bp.route('/companies')
@admin_required
def companies():
    """Companies and eligibility criteria directory."""
    companies_list = Company.query.order_by(Company.created_at.desc()).all()
    return render_template('admin/companies.html', companies=companies_list)


@admin_bp.route('/companies/add', methods=['GET', 'POST'])
@admin_required
def add_company():
    """Create a new company and configure recruitment eligibility criteria."""
    admin_user = get_current_user()
    form = CompanyForm()

    if form.validate_on_submit():
        try:
            # Create Company
            company = Company(
                name=form.name.data.strip(),
                website=form.website.data.strip() if form.website.data else None,
                description=form.description.data.strip() if form.description.data else None,
                is_active=form.is_active.data
            )
            db.session.add(company)
            db.session.flush()

            # Create Criteria
            criteria = CompanyEligibilityCriteria(
                company_id=company.id,
                job_role=form.job_role.data.strip(),
                package_range=form.package_range.data.strip(),
                min_cgpa=form.min_cgpa.data,
                max_backlogs=form.max_backlogs.data,
                min_attendance=form.min_attendance.data or 70.0,
                min_aptitude=form.min_aptitude.data or 60.0,
                eligible_branches=form.eligible_branches.data,
                application_deadline=form.application_deadline.data,
                is_active=form.is_active.data
            )
            db.session.add(criteria)
            db.session.flush()

            # Process required skills
            if form.required_skills_input.data:
                skill_names = [s.strip() for s in form.required_skills_input.data.split(',') if s.strip()]
                for s_name in skill_names:
                    skill = Skill.query.filter(db.func.lower(Skill.name) == s_name.lower()).first()
                    if not skill:
                        skill = Skill(name=s_name, category='technical')
                        db.session.add(skill)
                        db.session.flush()
                    
                    req_skill = CompanyRequiredSkill(
                        criteria_id=criteria.id,
                        skill_id=skill.id,
                        is_mandatory=True
                    )
                    db.session.add(req_skill)

            db.session.commit()

            log_action(
                admin_user=admin_user,
                action_type="CREATE",
                entity_name="Company",
                entity_id=company.id,
                description=f"Created company {company.name} for role {criteria.job_role}."
            )

            flash(f"Company '{company.name}' added successfully!", 'success')
            return redirect(url_for('admin.companies'))

        except Exception as e:
            db.session.rollback()
            flash(f"Error adding company: {str(e)}", 'danger')

    return render_template('admin/company_form.html', form=form, title='Add New Recruiting Company')


@admin_bp.route('/companies/<int:company_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_company(company_id):
    """Edit company profile and eligibility criteria."""
    admin_user = get_current_user()
    company = Company.query.get_or_404(company_id)
    criteria = company.criteria.first()

    form = CompanyForm()

    if request.method == 'GET':
        form.name.data = company.name
        form.website.data = company.website
        form.description.data = company.description
        form.is_active.data = company.is_active

        if criteria:
            form.job_role.data = criteria.job_role
            form.package_range.data = criteria.package_range
            form.min_cgpa.data = criteria.min_cgpa
            form.max_backlogs.data = criteria.max_backlogs
            form.min_attendance.data = criteria.min_attendance
            form.min_aptitude.data = criteria.min_aptitude
            form.eligible_branches.data = criteria.eligible_branches
            form.application_deadline.data = criteria.application_deadline
            
            existing_skills = [rs.skill.name for rs in criteria.required_skills.all()]
            form.required_skills_input.data = ', '.join(existing_skills)

    if form.validate_on_submit():
        try:
            company.name = form.name.data.strip()
            company.website = form.website.data.strip() if form.website.data else None
            company.description = form.description.data.strip() if form.description.data else None
            company.is_active = form.is_active.data

            if not criteria:
                criteria = CompanyEligibilityCriteria(company_id=company.id)
                db.session.add(criteria)

            criteria.job_role = form.job_role.data.strip()
            criteria.package_range = form.package_range.data.strip()
            criteria.min_cgpa = form.min_cgpa.data
            criteria.max_backlogs = form.max_backlogs.data
            criteria.min_attendance = form.min_attendance.data or 70.0
            criteria.min_aptitude = form.min_aptitude.data or 60.0
            criteria.eligible_branches = form.eligible_branches.data
            criteria.application_deadline = form.application_deadline.data
            criteria.is_active = form.is_active.data

            # Clear and update required skills
            CompanyRequiredSkill.query.filter_by(criteria_id=criteria.id).delete()
            if form.required_skills_input.data:
                skill_names = [s.strip() for s in form.required_skills_input.data.split(',') if s.strip()]
                for s_name in skill_names:
                    skill = Skill.query.filter(db.func.lower(Skill.name) == s_name.lower()).first()
                    if not skill:
                        skill = Skill(name=s_name, category='technical')
                        db.session.add(skill)
                        db.session.flush()
                    
                    req_skill = CompanyRequiredSkill(
                        criteria_id=criteria.id,
                        skill_id=skill.id,
                        is_mandatory=True
                    )
                    db.session.add(req_skill)

            db.session.commit()

            log_action(
                admin_user=admin_user,
                action_type="UPDATE",
                entity_name="Company",
                entity_id=company.id,
                description=f"Updated company {company.name} and eligibility rules."
            )

            flash(f"Company '{company.name}' updated successfully!", 'success')
            return redirect(url_for('admin.companies'))

        except Exception as e:
            db.session.rollback()
            flash(f"Error updating company: {str(e)}", 'danger')

    return render_template('admin/company_form.html', form=form, company=company, title=f'Edit {company.name}')


@admin_bp.route('/companies/<int:company_id>/toggle-status', methods=['POST'])
@admin_required
def toggle_company_status(company_id):
    """Toggles active/inactive recruitment status for a company."""
    admin_user = get_current_user()
    company = Company.query.get_or_404(company_id)

    company.is_active = not company.is_active
    for crit in company.criteria:
        crit.is_active = company.is_active
    db.session.commit()

    action = "Activated" if company.is_active else "Deactivated"
    log_action(
        admin_user=admin_user,
        action_type="STATUS_CHANGE",
        entity_name="Company",
        entity_id=company.id,
        description=f"{action} recruitment for company {company.name}."
    )

    flash(f"Company {company.name} recruitment {action.lower()}.", 'success')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/companies/<int:company_id>/delete', methods=['POST'])
@admin_required
def delete_company(company_id):
    """Deletes a company and its criteria."""
    admin_user = get_current_user()
    company = Company.query.get_or_404(company_id)
    name = company.name

    db.session.delete(company)
    db.session.commit()

    log_action(
        admin_user=admin_user,
        action_type="DELETE",
        entity_name="Company",
        entity_id=company_id,
        description=f"Deleted company {name} from database."
    )

    flash(f"Company {name} deleted successfully.", 'info')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/reports')
@admin_required
def reports():
    """Administrative analytics and export center."""
    total_students = User.query.filter_by(role='student').count()
    total_companies = Company.query.count()
    total_predictions = Prediction.query.count()
    
    # Readiness stats
    readiness_breakdown = {
        'Excellent': Prediction.query.filter_by(readiness_level='Excellent').count(),
        'High': Prediction.query.filter_by(readiness_level='High').count(),
        'Moderate': Prediction.query.filter_by(readiness_level='Moderate').count(),
        'Low': Prediction.query.filter_by(readiness_level='Low').count()
    }

    return render_template(
        'admin/reports.html',
        total_students=total_students,
        total_companies=total_companies,
        total_predictions=total_predictions,
        readiness_breakdown=readiness_breakdown
    )


@admin_bp.route('/messages')
@admin_required
def messages():
    """Inquiries sent via contact form."""
    all_messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return render_template('admin/messages.html', messages=all_messages)


@admin_bp.route('/messages/<int:msg_id>/mark-read', methods=['POST'])
@admin_required
def mark_message_read(msg_id):
    msg = ContactMessage.query.get_or_404(msg_id)
    msg.is_read = True
    db.session.commit()
    return redirect(url_for('admin.messages'))


@admin_bp.route('/messages/<int:msg_id>/delete', methods=['POST'])
@admin_required
def delete_message(msg_id):
    msg = ContactMessage.query.get_or_404(msg_id)
    db.session.delete(msg)
    db.session.commit()
    flash('Message deleted.', 'info')
    return redirect(url_for('admin.messages'))


@admin_bp.route('/audit-log')
@admin_required
def audit_log():
    """Administrative action audit history."""
    page = request.args.get('page', 1, type=int)
    action_filter = request.args.get('action', '')
    
    query = AuditLog.query
    if action_filter:
        query = query.filter_by(action_type=action_filter)

    pagination = query.order_by(AuditLog.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    logs = pagination.items

    return render_template('admin/audit_log.html', logs=logs, pagination=pagination, action_filter=action_filter)

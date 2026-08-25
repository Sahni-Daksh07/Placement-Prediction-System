import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file, jsonify, abort
from backend.models import (
    db,
    User,
    StudentProfile,
    AcademicRecord,
    Skill,
    StudentSkill,
    Certification,
    Internship,
    Project,
    Resume,
    Prediction,
    Notification
)
from backend.forms import (
    StudentProfileForm,
    AcademicRecordForm,
    AddSkillForm,
    CertificationForm,
    InternshipForm,
    ProjectForm,
    ResumeUploadForm
)
from backend.services.auth_service import student_required, get_current_user
from backend.services.prediction_service import generate_student_prediction, get_latest_prediction
from backend.services.eligibility_service import get_all_companies_eligibility
from backend.services.skill_gap_service import analyze_skill_gaps, get_recommended_courses_and_certifications
from backend.services.recommendation_service import get_company_recommendations
from backend.services.upload_service import save_student_resume, delete_student_resume, get_student_resume_path

student_bp = Blueprint('student', __name__, url_prefix='/student')


@student_bp.route('/dashboard')
@student_required
def dashboard():
    """Student overview dashboard with KPI cards, prediction history chart, and quick links."""
    user = get_current_user()
    profile = user.profile
    academic = user.academic_record

    completion_pct = profile.calculate_completion_percentage() if profile else 0
    latest_pred = get_latest_prediction(user.id)

    # Fetch eligibility summary
    eligible_comps, ineligible_comps, _ = get_all_companies_eligibility(user)
    
    # Fetch skill gap summary
    gap_data = analyze_skill_gaps(user)

    # Fetch prediction history for Chart.js
    predictions = Prediction.query.filter_by(user_id=user.id).order_by(Prediction.created_at.asc()).all()
    chart_labels = [p.created_at.strftime('%d %b %Y') for p in predictions]
    chart_data = [p.probability for p in predictions]

    # Notifications
    notifications = Notification.query.filter_by(user_id=user.id, is_read=False).order_by(Notification.created_at.desc()).limit(5).all()

    return render_template(
        'student/dashboard.html',
        user=user,
        profile=profile,
        academic=academic,
        completion_pct=completion_pct,
        latest_pred=latest_pred,
        eligible_count=len(eligible_comps),
        missing_skills_count=gap_data['total_missing_count'],
        chart_labels=chart_labels,
        chart_data=chart_data,
        notifications=notifications
    )


@student_bp.route('/profile', methods=['GET', 'POST'])
@student_required
def profile():
    """Personal profile management."""
    user = get_current_user()
    profile = user.profile

    form = StudentProfileForm(obj=profile)
    if form.validate_on_submit():
        try:
            if not profile:
                profile = StudentProfile(user_id=user.id)
                db.session.add(profile)

            profile.full_name = form.full_name.data.strip()
            profile.phone = form.phone.data.strip() if form.phone.data else None
            profile.dob = form.dob.data
            profile.branch = form.branch.data
            profile.semester = form.semester.data
            profile.address = form.address.data.strip() if form.address.data else None

            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('student.profile'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error saving profile: {str(e)}', 'danger')

    completion_pct = profile.calculate_completion_percentage() if profile else 0
    return render_template('student/profile.html', user=user, profile=profile, form=form, completion_pct=completion_pct)


@student_bp.route('/academics', methods=['GET', 'POST'])
@student_required
def academics():
    """Academic record form (CGPA, backlogs, attendance, aptitude, percentages)."""
    user = get_current_user()
    academic = user.academic_record

    form = AcademicRecordForm(obj=academic)
    if form.validate_on_submit():
        try:
            if not academic:
                academic = AcademicRecord(user_id=user.id)
                db.session.add(academic)

            academic.cgpa = form.cgpa.data
            academic.semester_percentage = form.semester_percentage.data or (form.cgpa.data * 9.5)
            academic.ssc_marks = form.ssc_marks.data or (form.cgpa.data * 9.0)
            academic.hsc_marks = form.hsc_marks.data or (form.cgpa.data * 8.8)
            academic.backlogs = form.backlogs.data
            academic.attendance = form.attendance.data
            academic.aptitude_score = form.aptitude_score.data
            academic.extracurricular = form.extracurricular.data
            academic.placement_training = form.placement_training.data

            db.session.commit()
            flash('Academic record updated successfully!', 'success')
            return redirect(url_for('student.academics'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error saving academic record: {str(e)}', 'danger')

    return render_template('student/academics.html', user=user, academic=academic, form=form)


@student_bp.route('/skills', methods=['GET', 'POST'])
@student_required
def skills():
    """Skills, Certifications, Internships, and Projects management."""
    user = get_current_user()
    skill_form = AddSkillForm()
    cert_form = CertificationForm()
    intern_form = InternshipForm()
    proj_form = ProjectForm()

    all_skills = user.skills.all()
    all_certs = user.certifications.all()
    all_interns = user.internships.all()
    all_projects = user.projects.all()

    # Predefined searchable skill suggestions
    available_catalog_skills = Skill.query.order_by(Skill.name).all()

    return render_template(
        'student/skills.html',
        user=user,
        skill_form=skill_form,
        cert_form=cert_form,
        intern_form=intern_form,
        proj_form=proj_form,
        all_skills=all_skills,
        all_certs=all_certs,
        all_interns=all_interns,
        all_projects=all_projects,
        available_catalog_skills=available_catalog_skills
    )


@student_bp.route('/skills/add', methods=['POST'])
@student_required
def add_skill():
    """Adds a skill to the student's profile without allowing duplicates."""
    user = get_current_user()
    form = AddSkillForm()

    if form.validate_on_submit():
        skill_name = form.skill_name.data.strip()
        category = form.category.data
        proficiency = form.proficiency_level.data

        # Find or create skill in global catalog
        skill = Skill.query.filter(db.func.lower(Skill.name) == skill_name.lower()).first()
        if not skill:
            skill = Skill(name=skill_name, category=category)
            db.session.add(skill)
            db.session.flush()

        # Check if student already has this skill
        existing = StudentSkill.query.filter_by(user_id=user.id, skill_id=skill.id).first()
        if existing:
            flash(f"You already have '{skill.name}' in your skill set. Updating proficiency.", 'info')
            existing.proficiency_level = proficiency
        else:
            student_skill = StudentSkill(
                user_id=user.id,
                skill_id=skill.id,
                proficiency_level=proficiency
            )
            db.session.add(student_skill)
            flash(f"Skill '{skill.name}' added successfully!", 'success')

        db.session.commit()
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{field}: {error}", 'danger')

    return redirect(url_for('student.skills'))


@student_bp.route('/skills/delete/<int:skill_id>', methods=['POST'])
@student_required
def delete_skill(skill_id):
    """Deletes a skill from the student's profile."""
    user = get_current_user()
    student_skill = StudentSkill.query.filter_by(user_id=user.id, skill_id=skill_id).first_or_404()
    
    skill_name = student_skill.skill.name
    db.session.delete(student_skill)
    db.session.commit()
    flash(f"Skill '{skill_name}' removed.", 'info')
    return redirect(url_for('student.skills'))


@student_bp.route('/certifications/add', methods=['POST'])
@student_required
def add_certification():
    """Adds a certification."""
    user = get_current_user()
    form = CertificationForm()
    if form.validate_on_submit():
        cert = Certification(
            user_id=user.id,
            name=form.name.data.strip(),
            issuing_organization=form.issuing_organization.data.strip(),
            issue_date=form.issue_date.data,
            credential_id=form.credential_id.data.strip() if form.credential_id.data else None,
            credential_url=form.credential_url.data.strip() if form.credential_url.data else None
        )
        db.session.add(cert)
        db.session.commit()
        flash('Certification added successfully!', 'success')
    return redirect(url_for('student.skills'))


@student_bp.route('/certifications/delete/<int:cert_id>', methods=['POST'])
@student_required
def delete_certification(cert_id):
    user = get_current_user()
    cert = Certification.query.filter_by(id=cert_id, user_id=user.id).first_or_404()
    db.session.delete(cert)
    db.session.commit()
    flash('Certification deleted.', 'info')
    return redirect(url_for('student.skills'))


@student_bp.route('/internships/add', methods=['POST'])
@student_required
def add_internship():
    user = get_current_user()
    form = InternshipForm()
    if form.validate_on_submit():
        intern = Internship(
            user_id=user.id,
            company_name=form.company_name.data.strip(),
            role=form.role.data.strip(),
            duration_months=form.duration_months.data,
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            description=form.description.data.strip() if form.description.data else None
        )
        db.session.add(intern)
        db.session.commit()
        flash('Internship record added successfully!', 'success')
    return redirect(url_for('student.skills'))


@student_bp.route('/internships/delete/<int:intern_id>', methods=['POST'])
@student_required
def delete_internship(intern_id):
    user = get_current_user()
    intern = Internship.query.filter_by(id=intern_id, user_id=user.id).first_or_404()
    db.session.delete(intern)
    db.session.commit()
    flash('Internship record removed.', 'info')
    return redirect(url_for('student.skills'))


@student_bp.route('/projects/add', methods=['POST'])
@student_required
def add_project():
    user = get_current_user()
    form = ProjectForm()
    if form.validate_on_submit():
        proj = Project(
            user_id=user.id,
            title=form.title.data.strip(),
            description=form.description.data.strip(),
            tech_stack=form.tech_stack.data.strip() if form.tech_stack.data else None,
            role=form.role.data.strip() if form.role.data else None,
            duration_months=form.duration_months.data or 1,
            project_url=form.project_url.data.strip() if form.project_url.data else None,
            github_url=form.github_url.data.strip() if form.github_url.data else None
        )
        db.session.add(proj)
        db.session.commit()
        flash('Project record added successfully!', 'success')
    return redirect(url_for('student.skills'))


@student_bp.route('/projects/delete/<int:proj_id>', methods=['POST'])
@student_required
def delete_project(proj_id):
    user = get_current_user()
    proj = Project.query.filter_by(id=proj_id, user_id=user.id).first_or_404()
    db.session.delete(proj)
    db.session.commit()
    flash('Project record removed.', 'info')
    return redirect(url_for('student.skills'))


@student_bp.route('/resume', methods=['GET', 'POST'])
@student_required
def resume():
    """Resume upload, preview status, and replacement page."""
    user = get_current_user()
    form = ResumeUploadForm()

    if form.validate_on_submit():
        file = form.resume_file.data
        success, msg = save_student_resume(user, file)
        if success:
            flash(msg, 'success')
        else:
            flash(msg, 'danger')
        return redirect(url_for('student.resume'))

    return render_template('student/resume.html', user=user, resume=user.resume, form=form)


@student_bp.route('/resume/delete', methods=['POST'])
@student_required
def delete_resume():
    """Deletes uploaded resume."""
    user = get_current_user()
    success, msg = delete_student_resume(user)
    if success:
        flash(msg, 'info')
    else:
        flash(msg, 'danger')
    return redirect(url_for('student.resume'))


@student_bp.route('/resume/download')
@student_required
def download_resume():
    """Securely downloads student's own resume."""
    user = get_current_user()
    target_resume, error = get_student_resume_path(user, user.id)
    if error:
        flash(error, 'danger')
        return redirect(url_for('student.resume'))

    return send_file(
        target_resume.file_path,
        as_attachment=True,
        download_name=target_resume.original_name,
        mimetype='application/pdf'
    )


@student_bp.route('/predict', methods=['GET', 'POST'])
@student_required
def predict():
    """Placement Prediction interface with scikit-learn ML inference."""
    user = get_current_user()
    latest_pred = get_latest_prediction(user.id)
    predictions_history = Prediction.query.filter_by(user_id=user.id).order_by(Prediction.created_at.desc()).all()
    
    # Check if student is ready for prediction
    ready = user.profile.is_prediction_ready() if user.profile else False

    if request.method == 'POST':
        if not ready:
            flash('Please complete your profile, CGPA, aptitude score, and at least 1 technical skill before running prediction.', 'warning')
            return redirect(url_for('student.predict'))

        try:
            new_pred = generate_student_prediction(user)
            flash(f"Prediction generated successfully! Your placement likelihood is {new_pred.probability:.1f}%.", 'success')
            return redirect(url_for('student.predict'))
        except Exception as e:
            flash(f"Error running prediction model: {str(e)}", 'danger')

    return render_template(
        'student/predict.html',
        user=user,
        latest_pred=latest_pred,
        predictions_history=predictions_history,
        ready=ready
    )


@student_bp.route('/companies')
@student_required
def companies():
    """Company listing and eligibility checker with dynamic filter."""
    user = get_current_user()
    role_filter = request.args.get('role', '')
    status_filter = request.args.get('status', '')

    eligible_comps, ineligible_comps, all_comps = get_all_companies_eligibility(
        user, role_filter=role_filter, status_filter=status_filter
    )

    return render_template(
        'student/companies.html',
        user=user,
        eligible_comps=eligible_comps,
        ineligible_comps=ineligible_comps,
        all_comps=all_comps,
        role_filter=role_filter,
        status_filter=status_filter
    )


@student_bp.route('/skill-gap')
@student_required
def skill_gap():
    """Skill-gap analysis page showing missing skills, priority levels, and learning pathways."""
    user = get_current_user()
    gap_data = analyze_skill_gaps(user)
    pathways = get_recommended_courses_and_certifications(user)

    return render_template(
        'student/skill_gap.html',
        user=user,
        gap_data=gap_data,
        pathways=pathways
    )


@student_bp.route('/recommendations')
@student_required
def recommendations():
    """Personalized company recommendations and fit ranking."""
    user = get_current_user()
    recommendations_list = get_company_recommendations(user, limit=12)

    return render_template(
        'student/recommendations.html',
        user=user,
        recommendations=recommendations_list
    )


@student_bp.route('/reports')
@student_required
def reports():
    """Reports hub for student reports (printable HTML & downloadable CSV)."""
    user = get_current_user()
    latest_pred = get_latest_prediction(user.id)
    eligible_comps, _, _ = get_all_companies_eligibility(user)
    gap_data = analyze_skill_gaps(user)

    return render_template(
        'student/reports.html',
        user=user,
        latest_pred=latest_pred,
        eligible_count=len(eligible_comps),
        gap_data=gap_data
    )


@student_bp.route('/notifications/<int:notif_id>/mark-read', methods=['POST'])
@student_required
def mark_notification_read(notif_id):
    """Marks in-app notification as read."""
    user = get_current_user()
    notif = Notification.query.filter_by(id=notif_id, user_id=user.id).first_or_404()
    notif.is_read = True
    db.session.commit()
    return jsonify({'success': True})

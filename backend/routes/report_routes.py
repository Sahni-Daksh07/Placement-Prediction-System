import io
import csv
from datetime import datetime
from flask import Blueprint, Response, render_template, request, make_response, abort
from backend.models import (
    User,
    StudentProfile,
    AcademicRecord,
    Company,
    Prediction,
    Skill
)
from backend.services.auth_service import student_required, admin_required, get_current_user
from backend.services.prediction_service import get_latest_prediction
from backend.services.eligibility_service import get_all_companies_eligibility
from backend.services.skill_gap_service import analyze_skill_gaps
from backend.services.audit_service import log_action

report_bp = Blueprint('report', __name__, url_prefix='/reports')


# -------------------------------------------------------------
# STUDENT CSV & PRINT REPORTS
# -------------------------------------------------------------

@report_bp.route('/student/profile.csv')
@student_required
def export_student_profile_csv():
    """Exports student profile and skills data as CSV."""
    user = get_current_user()
    p = user.profile
    ar = user.academic_record

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(['Placement Prediction System - Student Profile Report'])
    writer.writerow(['Generated At', datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')])
    writer.writerow([])
    writer.writerow(['Personal Information'])
    writer.writerow(['Full Name', p.full_name if p else 'N/A'])
    writer.writerow(['Email', user.email])
    writer.writerow(['Phone', p.phone if p else 'N/A'])
    writer.writerow(['Branch', p.branch if p else 'N/A'])
    writer.writerow(['Semester', p.semester if p else 'N/A'])
    writer.writerow(['Date of Birth', p.dob.strftime('%Y-%m-%d') if p and p.dob else 'N/A'])
    writer.writerow(['Address', p.address if p else 'N/A'])
    writer.writerow([])
    writer.writerow(['Academic Performance'])
    writer.writerow(['CGPA', ar.cgpa if ar else 0.0])
    writer.writerow(['Backlogs', ar.backlogs if ar else 0])
    writer.writerow(['Attendance (%)', ar.attendance if ar else 0.0])
    writer.writerow(['Aptitude Score', ar.aptitude_score if ar else 0.0])
    writer.writerow(['10th / SSC (%)', ar.ssc_marks if ar else 0.0])
    writer.writerow(['12th / HSC (%)', ar.hsc_marks if ar else 0.0])
    writer.writerow([])
    writer.writerow(['Skills Catalog'])
    writer.writerow(['Skill Name', 'Category', 'Proficiency Level'])
    for s in user.skills:
        writer.writerow([s.skill.name, s.skill.category, s.proficiency_level])

    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = f'attachment; filename=student_profile_{user.id}.csv'
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    return response


@report_bp.route('/student/predictions.csv')
@student_required
def export_student_predictions_csv():
    """Exports prediction history for the student."""
    user = get_current_user()
    predictions = user.predictions.all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(['Prediction ID', 'Date & Time (UTC)', 'Placement Probability (%)', 'Readiness Level', 'Recommended Job Role'])
    for p in predictions:
        writer.writerow([
            p.id,
            p.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            f"{p.probability:.2f}",
            p.readiness_level,
            p.recommended_role
        ])

    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = f'attachment; filename=prediction_history_{user.id}.csv'
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    return response


@report_bp.route('/student/eligibility.csv')
@student_required
def export_student_eligibility_csv():
    """Exports company eligibility breakdown for the student."""
    user = get_current_user()
    _, _, all_comps = get_all_companies_eligibility(user)

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(['Company Name', 'Job Role', 'Package Range', 'Eligibility Status', 'Match %', 'Missing Requirements / Reasons'])
    for item in all_comps:
        reasons_str = "; ".join(item['reasons']) if not item['is_eligible'] else 'All criteria fulfilled'
        writer.writerow([
            item['company'].name,
            item['criteria'].job_role,
            item['criteria'].package_range,
            'Eligible' if item['is_eligible'] else 'Ineligible',
            f"{item['match_percentage']:.1f}%",
            reasons_str
        ])

    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = f'attachment; filename=company_eligibility_{user.id}.csv'
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    return response


@report_bp.route('/student/skill-gap.csv')
@student_required
def export_student_skill_gap_csv():
    """Exports skill-gap analysis as CSV."""
    user = get_current_user()
    gap_data = analyze_skill_gaps(user)

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(['Missing Skill', 'Category', 'Recruiter Demand Count', 'Priority Level', 'Target Companies Requiring Skill', 'Companies Unlocked If Acquired'])
    for item in gap_data['missing_tech_skills'] + gap_data['missing_soft_skills']:
        writer.writerow([
            item['name'],
            item['category'],
            item['demand_count'],
            item['priority'],
            "; ".join(item['all_target_companies']),
            "; ".join(item['unlockable_companies']) if item['unlockable_companies'] else 'Requires other criteria'
        ])

    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = f'attachment; filename=skill_gap_analysis_{user.id}.csv'
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    return response


@report_bp.route('/student/prediction/print')
@student_required
def print_student_prediction():
    """Printable HTML report of latest prediction score and recommendations."""
    user = get_current_user()
    latest_pred = get_latest_prediction(user.id)
    if not latest_pred:
        abort(404)

    eligible_comps, _, _ = get_all_companies_eligibility(user)
    gap_data = analyze_skill_gaps(user)

    return render_template(
        'reports/print_prediction.html',
        user=user,
        profile=user.profile,
        academic=user.academic_record,
        prediction=latest_pred,
        eligible_count=len(eligible_comps),
        gap_data=gap_data
    )


# -------------------------------------------------------------
# ADMINISTRATOR CSV & PRINT REPORTS
# -------------------------------------------------------------

@report_bp.route('/admin/students.csv')
@admin_required
def export_admin_students_csv():
    """Exports full student roster with academic and placement metrics."""
    admin_user = get_current_user()
    students = User.query.filter_by(role='student').all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        'Student ID',
        'Full Name',
        'Email',
        'Branch',
        'Semester',
        'Phone',
        'CGPA',
        'Backlogs',
        'Attendance (%)',
        'Aptitude Score',
        'Skills Count',
        'Projects Count',
        'Internships Count',
        'Latest Prediction Prob (%)',
        'Readiness Level',
        'Recommended Role',
        'Account Status',
        'Registration Date'
    ])

    for s in students:
        p = s.profile
        ar = s.academic_record
        latest_pred = s.predictions.first()

        writer.writerow([
            s.id,
            p.full_name if p else 'N/A',
            s.email,
            p.branch if p else 'N/A',
            p.semester if p else 'N/A',
            p.phone if p else 'N/A',
            ar.cgpa if ar else 0.0,
            ar.backlogs if ar else 0,
            ar.attendance if ar else 0.0,
            ar.aptitude_score if ar else 0.0,
            s.skills.count(),
            s.projects.count(),
            s.internships.count(),
            f"{latest_pred.probability:.1f}" if latest_pred else 'N/A',
            latest_pred.readiness_level if latest_pred else 'Not Evaluated',
            latest_pred.recommended_role if latest_pred else 'N/A',
            'Active' if s.is_active else 'Inactive',
            s.created_at.strftime('%Y-%m-%d')
        ])

    log_action(admin_user, 'EXPORT', 'Student Roster', 'Exported full students roster CSV.')

    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = f'attachment; filename=placement_students_roster_{datetime.utcnow().strftime("%Y%m%d")}.csv'
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    return response


@report_bp.route('/admin/companies.csv')
@admin_required
def export_admin_companies_csv():
    """Exports company and criteria catalogue."""
    admin_user = get_current_user()
    companies = Company.query.all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        'Company ID',
        'Company Name',
        'Website',
        'Recruitment Status',
        'Job Role',
        'Salary Package',
        'Min CGPA',
        'Max Backlogs Allowed',
        'Min Attendance (%)',
        'Min Aptitude',
        'Eligible Branches',
        'Required Skills',
        'Application Deadline'
    ])

    for c in companies:
        for crit in c.criteria:
            skills = ", ".join([rs.skill.name for rs in crit.required_skills.all()])
            branches = ", ".join(crit.eligible_branches)
            writer.writerow([
                c.id,
                c.name,
                c.website or 'N/A',
                'Active' if c.is_active else 'Inactive',
                crit.job_role,
                crit.package_range,
                crit.min_cgpa,
                crit.max_backlogs,
                crit.min_attendance,
                crit.min_aptitude,
                branches,
                skills,
                crit.application_deadline.strftime('%Y-%m-%d') if crit.application_deadline else 'Open'
            ])

    log_action(admin_user, 'EXPORT', 'Companies Catalog', 'Exported companies and eligibility criteria CSV.')

    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = f'attachment; filename=companies_criteria_{datetime.utcnow().strftime("%Y%m%d")}.csv'
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    return response


@report_bp.route('/admin/predictions.csv')
@admin_required
def export_admin_predictions_csv():
    """Exports complete log of ML predictions."""
    admin_user = get_current_user()
    predictions = Prediction.query.order_by(Prediction.created_at.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        'Prediction ID',
        'Student ID',
        'Student Name',
        'Email',
        'Branch',
        'Probability (%)',
        'Readiness Level',
        'Recommended Role',
        'Timestamp (UTC)'
    ])

    for p in predictions:
        student = p.user
        profile = student.profile if student else None
        writer.writerow([
            p.id,
            student.id if student else 'N/A',
            profile.full_name if profile else 'N/A',
            student.email if student else 'N/A',
            profile.branch if profile else 'N/A',
            f"{p.probability:.2f}",
            p.readiness_level,
            p.recommended_role,
            p.created_at.strftime('%Y-%m-%d %H:%M:%S')
        ])

    log_action(admin_user, 'EXPORT', 'Predictions', 'Exported prediction logs CSV.')

    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = f'attachment; filename=all_predictions_{datetime.utcnow().strftime("%Y%m%d")}.csv'
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    return response


@report_bp.route('/admin/summary/print')
@admin_required
def print_admin_summary():
    """Printable placement executive summary report."""
    total_students = User.query.filter_by(role='student').count()
    total_companies = Company.query.filter_by(is_active=True).count()
    total_predictions = Prediction.query.count()
    
    # Branch statistics
    students = User.query.filter_by(role='student').all()
    branch_stats = {}
    for s in students:
        if s.profile and s.profile.branch:
            b = s.profile.branch
            if b not in branch_stats:
                branch_stats[b] = {'count': 0, 'avg_cgpa': [], 'placed_pred_high': 0}
            branch_stats[b]['count'] += 1
            if s.academic_record and s.academic_record.cgpa:
                branch_stats[b]['avg_cgpa'].append(s.academic_record.cgpa)
            latest = s.predictions.first()
            if latest and latest.probability >= 70:
                branch_stats[b]['placed_pred_high'] += 1

    for b, data in branch_stats.items():
        data['avg_cgpa_val'] = round(sum(data['avg_cgpa']) / len(data['avg_cgpa']), 2) if data['avg_cgpa'] else 0.0

    return render_template(
        'reports/print_summary.html',
        total_students=total_students,
        total_companies=total_companies,
        total_predictions=total_predictions,
        branch_stats=branch_stats,
        generated_at=datetime.utcnow().strftime('%d %B %Y, %H:%M UTC')
    )

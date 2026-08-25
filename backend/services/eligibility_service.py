from datetime import date
from backend.models import Company, CompanyEligibilityCriteria


def evaluate_company_eligibility(user, criteria):
    """
    Evaluates whether a student meets all eligibility criteria for a specific company role.
    Returns:
        is_eligible: bool
        reasons: list of str (empty if eligible, reasons for ineligibility if not)
        matching_skills: list of str
        missing_skills: list of str
        match_percentage: float
    """
    reasons = []
    student_profile = user.profile
    academic = user.academic_record

    # 1. Academic Record Presence
    if not academic or not student_profile:
        return {
            'is_eligible': False,
            'reasons': ['Academic record and profile must be completed first.'],
            'matching_skills': [],
            'missing_skills': [],
            'match_percentage': 0.0
        }

    # 2. CGPA check
    if academic.cgpa < criteria.min_cgpa:
        reasons.append(f"Current CGPA ({academic.cgpa:.2f}) is below minimum requirement ({criteria.min_cgpa:.2f}).")

    # 3. Backlog check
    if academic.backlogs > criteria.max_backlogs:
        reasons.append(f"Has {academic.backlogs} active backlogs (Maximum allowed is {criteria.max_backlogs}).")

    # 4. Branch check
    eligible_branches = [b.lower().strip() for b in criteria.eligible_branches]
    student_branch = student_profile.branch.lower().strip() if student_profile.branch else ''
    
    # Allow if 'all' or 'any' or branch matches
    branch_match = any(
        eb in ['all', 'any', 'all branches', 'any branch'] or eb in student_branch or student_branch in eb
        for eb in eligible_branches
    )
    if not branch_match:
        reasons.append(f"Branch '{student_profile.branch}' is not in eligible branches ({', '.join(criteria.eligible_branches)}).")

    # 5. Attendance check
    if criteria.min_attendance and academic.attendance < criteria.min_attendance:
        reasons.append(f"Attendance ({academic.attendance:.1f}%) is below required minimum ({criteria.min_attendance:.1f}%).")

    # 6. Aptitude check
    if criteria.min_aptitude and academic.aptitude_score < criteria.min_aptitude:
        reasons.append(f"Aptitude score ({academic.aptitude_score:.1f}) is below required minimum ({criteria.min_aptitude:.1f}).")

    # 7. Application Deadline check
    if criteria.application_deadline and criteria.application_deadline < date.today():
        reasons.append(f"Application deadline ({criteria.application_deadline.strftime('%d %b %Y')}) has passed.")

    # 8. Skill Matching
    student_skill_names = {s.skill.name.lower(): s.skill.name for s in user.skills}
    required_skills_list = criteria.required_skills.all()
    
    matching_skills = []
    missing_skills = []

    for req in required_skills_list:
        req_name = req.skill.name
        if req_name.lower() in student_skill_names:
            matching_skills.append(req_name)
        else:
            missing_skills.append(req_name)
            if req.is_mandatory:
                reasons.append(f"Missing mandatory required skill: '{req_name}'.")

    # Calculate overall match percentage
    total_req_skills = len(required_skills_list)
    skill_score = (len(matching_skills) / total_req_skills * 100) if total_req_skills > 0 else 100.0
    
    cgpa_ratio = min(academic.cgpa / max(criteria.min_cgpa, 6.0), 1.2) * 100
    match_percentage = round((0.5 * skill_score) + (0.5 * min(cgpa_ratio, 100.0)), 1)

    is_eligible = (len(reasons) == 0)

    return {
        'is_eligible': is_eligible,
        'reasons': reasons,
        'matching_skills': matching_skills,
        'missing_skills': missing_skills,
        'match_percentage': match_percentage
    }


def get_all_companies_eligibility(user, branch_filter=None, role_filter=None, status_filter=None):
    """
    Evaluates student eligibility across all active companies and criteria.
    Returns categorized lists: eligible_list, ineligible_list, and all_results.
    """
    companies = Company.query.filter_by(is_active=True).all()
    
    eligible_list = []
    ineligible_list = []
    all_results = []

    for company in companies:
        for crit in company.criteria.filter_by(is_active=True).all():
            # Apply filters
            if role_filter and role_filter.lower() not in crit.job_role.lower():
                continue
            if branch_filter and branch_filter not in crit.eligible_branches and 'All' not in crit.eligible_branches:
                continue

            eval_res = evaluate_company_eligibility(user, crit)
            
            result_item = {
                'company': company,
                'criteria': crit,
                'is_eligible': eval_res['is_eligible'],
                'reasons': eval_res['reasons'],
                'matching_skills': eval_res['matching_skills'],
                'missing_skills': eval_res['missing_skills'],
                'match_percentage': eval_res['match_percentage']
            }

            all_results.append(result_item)
            if eval_res['is_eligible']:
                eligible_list.append(result_item)
            else:
                ineligible_list.append(result_item)

    if status_filter == 'eligible':
        return eligible_list, [], eligible_list
    elif status_filter == 'ineligible':
        return [], ineligible_list, ineligible_list

    return eligible_list, ineligible_list, all_results

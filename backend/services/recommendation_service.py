from backend.models import Company
from backend.services.eligibility_service import evaluate_company_eligibility
from backend.services.prediction_service import get_latest_prediction


def get_company_recommendations(user, limit=10):
    """
    Ranks companies using a weighted composite score of:
    - Placement prediction score
    - CGPA
    - Eligibility status
    - Skill match ratio
    - Project/internship relevance
    """
    academic = user.academic_record
    profile = user.profile
    
    if not academic or not profile:
        return []

    latest_pred = get_latest_prediction(user.id)
    pred_prob = latest_pred.probability if latest_pred else 50.0

    student_skills = {s.skill.name.lower() for s in user.skills}
    internships_count = user.internships.count()
    projects_count = user.projects.count()

    companies = Company.query.filter_by(is_active=True).all()
    recommendations = []

    for comp in companies:
        for crit in comp.criteria.filter_by(is_active=True).all():
            eval_res = evaluate_company_eligibility(user, crit)
            is_eligible = eval_res['is_eligible']
            matching_skills = eval_res['matching_skills']
            missing_skills = eval_res['missing_skills']
            all_reqs = [r.skill.name for r in crit.required_skills.all()]
            
            # 1. Skill Match Ratio (0 - 100)
            skill_ratio = (len(matching_skills) / len(all_reqs) * 100) if all_reqs else 90.0

            # 2. CGPA Score (0 - 100)
            cgpa_score = min((academic.cgpa / max(crit.min_cgpa, 6.0)) * 90, 100.0)

            # 3. Eligibility multiplier
            eligibility_bonus = 20.0 if is_eligible else 0.0

            # 4. Project & Internship Bonus (0 - 10)
            exp_bonus = min(internships_count * 4 + projects_count * 3, 10.0)

            # Composite Score Calculation (0 - 100)
            composite_score = (
                0.30 * pred_prob +
                0.25 * skill_ratio +
                0.20 * cgpa_score +
                0.15 * eligibility_bonus +
                0.10 * exp_bonus
            )
            composite_score = round(min(max(composite_score, 10.0), 99.5), 1)

            # Generate explainable "Why Recommended" rationale
            reasons_why = []
            if len(matching_skills) >= 2:
                reasons_why.append(f"Strong match for skills: {', '.join(matching_skills[:3])}")
            elif len(matching_skills) == 1:
                reasons_why.append(f"Proficient in required skill: {matching_skills[0]}")
            
            if is_eligible:
                reasons_why.append(f"100% meets all academic requirements (CGPA >= {crit.min_cgpa})")
            else:
                reasons_why.append(f"High profile alignment (Needs: {', '.join(missing_skills[:2]) if missing_skills else 'CGPA boost'})")

            if pred_prob >= 75:
                reasons_why.append(f"High placement readiness score ({pred_prob:.1f}%)")

            if internships_count >= 1:
                reasons_why.append(f"Validated industry internship experience")

            recommendation_text = " • ".join(reasons_why) if reasons_why else "Good general profile alignment for this role."

            recommendations.append({
                'company': comp,
                'criteria': crit,
                'match_percentage': composite_score,
                'is_eligible': is_eligible,
                'matching_skills': matching_skills,
                'missing_skills': missing_skills,
                'all_required_skills': all_reqs,
                'job_role': crit.job_role,
                'package_range': crit.package_range,
                'why_recommended': recommendation_text
            })

    # Sort descending by match score and eligibility
    recommendations.sort(key=lambda x: (x['is_eligible'], x['match_percentage']), reverse=True)
    return recommendations[:limit]

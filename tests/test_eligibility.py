from tests.conftest import login_helper
from backend.models import User, Company
from backend.services.eligibility_service import evaluate_company_eligibility, get_all_companies_eligibility
from backend.services.skill_gap_service import analyze_skill_gaps
from backend.services.recommendation_service import get_company_recommendations


def test_company_eligibility_evaluation(app, seed_data):
    """Tests deterministic criteria evaluation for eligible and ineligible candidates."""
    with app.app_context():
        user_a = User.query.filter_by(email='student.a@college.edu').first()
        user_b = User.query.filter_by(email='student.b@college.edu').first()

        elite_comp = Company.query.filter_by(name='Elite Corp').first()
        elite_crit = elite_comp.criteria.first()

        mass_comp = Company.query.filter_by(name='Mass Tech').first()
        mass_crit = mass_comp.criteria.first()

        # Student A vs Elite Corp -> Eligible
        res_a_elite = evaluate_company_eligibility(user_a, elite_crit)
        assert res_a_elite['is_eligible'] is True
        assert len(res_a_elite['reasons']) == 0

        # Student B vs Elite Corp -> Ineligible with multiple reasons
        res_b_elite = evaluate_company_eligibility(user_b, elite_crit)
        assert res_b_elite['is_eligible'] is False
        assert len(res_b_elite['reasons']) > 0
        reasons_text = " ".join(res_b_elite['reasons'])
        assert "CGPA" in reasons_text
        assert "backlogs" in reasons_text
        assert "Branch" in reasons_text
        assert "Missing mandatory required skill" in reasons_text

        # Student B vs Mass Tech -> Eligible
        res_b_mass = evaluate_company_eligibility(user_b, mass_crit)
        assert res_b_mass['is_eligible'] is True


def test_skill_gap_analysis(app, seed_data):
    """Tests skill-gap analysis identifies missing competencies for Student B."""
    with app.app_context():
        user_b = User.query.filter_by(email='student.b@college.edu').first()
        gap_data = analyze_skill_gaps(user_b)

        assert gap_data['total_missing_count'] > 0
        missing_names = [s['name'] for s in gap_data['missing_tech_skills']]
        assert 'Python' in missing_names
        assert 'Data Structures' in missing_names


def test_company_recommendations(app, seed_data):
    """Tests company recommendations engine generates ranked suggestions."""
    with app.app_context():
        user_a = User.query.filter_by(email='student.a@college.edu').first()
        recs = get_company_recommendations(user_a)

        assert len(recs) > 0
        assert recs[0]['match_percentage'] > 0
        assert len(recs[0]['why_recommended']) > 0

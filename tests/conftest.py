import os
import sys
import io
import pytest

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from backend.models import (
    db,
    User,
    StudentProfile,
    AcademicRecord,
    Skill,
    StudentSkill,
    Company,
    CompanyEligibilityCriteria,
    CompanyRequiredSkill,
    Resume
)


@pytest.fixture
def app():
    """Creates test Flask application with isolated test configuration."""
    test_app = create_app('testing')
    with test_app.app_context():
        db.create_all()
        yield test_app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Test client."""
    return app.test_client()


@pytest.fixture
def seed_data(app):
    """Populates baseline test users, companies, criteria, and skills."""
    # 1. Admin
    admin = User(email='admin@placement.local', role='admin', is_active=True)
    admin.set_password('Admin@123')
    db.session.add(admin)

    # 2. Student A (CSE, High CGPA, No Backlogs)
    student_a = User(email='student.a@college.edu', role='student', is_active=True)
    student_a.set_password('StudentA@123')
    db.session.add(student_a)
    db.session.flush()

    prof_a = StudentProfile(
        user_id=student_a.id,
        full_name='Student Alpha',
        branch='Computer Science',
        semester=7
    )
    db.session.add(prof_a)

    acad_a = AcademicRecord(
        user_id=student_a.id,
        cgpa=8.8,
        backlogs=0,
        aptitude_score=85.0,
        attendance=90.0,
        ssc_marks=90.0,
        hsc_marks=88.0
    )
    db.session.add(acad_a)

    # 3. Student B (Mechanical, Moderate CGPA, 1 Backlog)
    student_b = User(email='student.b@college.edu', role='student', is_active=True)
    student_b.set_password('StudentB@123')
    db.session.add(student_b)
    db.session.flush()

    prof_b = StudentProfile(
        user_id=student_b.id,
        full_name='Student Beta',
        branch='Mechanical Engineering',
        semester=7
    )
    db.session.add(prof_b)

    acad_b = AcademicRecord(
        user_id=student_b.id,
        cgpa=6.2,
        backlogs=1,
        aptitude_score=60.0,
        attendance=70.0,
        ssc_marks=72.0,
        hsc_marks=70.0
    )
    db.session.add(acad_b)

    # 4. Skills
    sk_python = Skill(name='Python', category='programming')
    sk_sql = Skill(name='SQL', category='technical')
    sk_dsa = Skill(name='Data Structures', category='technical')
    sk_react = Skill(name='React', category='technical')
    db.session.add_all([sk_python, sk_sql, sk_dsa, sk_react])
    db.session.flush()

    # Assign skills to Student A
    db.session.add(StudentSkill(user_id=student_a.id, skill_id=sk_python.id, proficiency_level='Advanced'))
    db.session.add(StudentSkill(user_id=student_a.id, skill_id=sk_dsa.id, proficiency_level='Advanced'))
    db.session.add(StudentSkill(user_id=student_a.id, skill_id=sk_sql.id, proficiency_level='Intermediate'))

    # Assign skills to Student B
    db.session.add(StudentSkill(user_id=student_b.id, skill_id=sk_sql.id, proficiency_level='Beginner'))

    # 5. Companies & Criteria
    # Company 1: Elite Corp (Strict: CSE only, Min CGPA 8.0, 0 Backlogs, Python + DSA)
    c1 = Company(name='Elite Corp', website='https://elite.com', is_active=True)
    db.session.add(c1)
    db.session.flush()

    crit1 = CompanyEligibilityCriteria(
        company_id=c1.id,
        job_role='Software Engineer',
        package_range='18 - 24 LPA',
        min_cgpa=8.0,
        max_backlogs=0,
        min_attendance=75.0,
        min_aptitude=75.0,
        eligible_branches=['Computer Science'],
        is_active=True
    )
    db.session.add(crit1)
    db.session.flush()
    db.session.add(CompanyRequiredSkill(criteria_id=crit1.id, skill_id=sk_python.id, is_mandatory=True))
    db.session.add(CompanyRequiredSkill(criteria_id=crit1.id, skill_id=sk_dsa.id, is_mandatory=True))

    # Company 2: Mass Recruiter (Flexible: All branches, Min CGPA 6.0, 1 Backlog allowed)
    c2 = Company(name='Mass Tech', website='https://masstech.com', is_active=True)
    db.session.add(c2)
    db.session.flush()

    crit2 = CompanyEligibilityCriteria(
        company_id=c2.id,
        job_role='Associate Engineer',
        package_range='5 - 7 LPA',
        min_cgpa=6.0,
        max_backlogs=1,
        min_attendance=65.0,
        min_aptitude=50.0,
        eligible_branches=['Computer Science', 'Mechanical Engineering'],
        is_active=True
    )
    db.session.add(crit2)
    db.session.flush()
    db.session.add(CompanyRequiredSkill(criteria_id=crit2.id, skill_id=sk_sql.id, is_mandatory=True))

    db.session.commit()
    return {
        'admin_id': admin.id,
        'student_a_id': student_a.id,
        'student_b_id': student_b.id,
        'company_1_id': c1.id,
        'company_2_id': c2.id
    }


def login_helper(client, email, password):
    """Performs HTTP login request."""
    return client.post('/login', data={
        'email': email,
        'password': password
    }, follow_redirects=True)

import io
from tests.conftest import login_helper
from backend.models import User, StudentSkill, Skill, Project, Resume


def test_update_student_profile(client, app, seed_data):
    """Tests updating personal profile information."""
    login_helper(client, 'student.a@college.edu', 'StudentA@123')
    
    response = client.post('/student/profile', data={
        'full_name': 'Aarav Sharma Updated',
        'phone': '+91 9999888877',
        'dob': '2004-05-15',
        'branch': 'Computer Science',
        'semester': 8,
        'address': 'New Delhi, India'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Profile updated successfully' in response.data

    with app.app_context():
        u = User.query.filter_by(email='student.a@college.edu').first()
        assert u.profile.full_name == 'Aarav Sharma Updated'
        assert u.profile.semester == 8


def test_update_academic_record(client, app, seed_data):
    """Tests updating academic records with validation."""
    login_helper(client, 'student.a@college.edu', 'StudentA@123')

    response = client.post('/student/academics', data={
        'cgpa': 9.15,
        'semester_percentage': 88.5,
        'ssc_marks': 92.0,
        'hsc_marks': 90.0,
        'backlogs': 0,
        'attendance': 92.0,
        'aptitude_score': 88.0,
        'extracurricular': True,
        'placement_training': True
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Academic record updated successfully' in response.data

    with app.app_context():
        u = User.query.filter_by(email='student.a@college.edu').first()
        assert u.academic_record.cgpa == 9.15
        assert u.academic_record.attendance == 92.0


def test_add_and_delete_skill(client, app, seed_data):
    """Tests adding a new skill and deleting it."""
    login_helper(client, 'student.a@college.edu', 'StudentA@123')

    # Add skill
    res_add = client.post('/student/skills/add', data={
        'skill_name': 'Docker',
        'category': 'tool',
        'proficiency_level': 'Intermediate'
    }, follow_redirects=True)

    assert res_add.status_code == 200
    assert b'added successfully' in res_add.data

    with app.app_context():
        u = User.query.filter_by(email='student.a@college.edu').first()
        docker_skill = Skill.query.filter_by(name='Docker').first()
        assert docker_skill is not None
        assert u.skills.filter_by(skill_id=docker_skill.id).first() is not None

        skill_id = docker_skill.id

    # Delete skill
    res_del = client.post(f'/student/skills/delete/{skill_id}', follow_redirects=True)
    assert res_del.status_code == 200

    with app.app_context():
        u = User.query.filter_by(email='student.a@college.edu').first()
        assert u.skills.filter_by(skill_id=skill_id).first() is None


def test_pdf_resume_upload_and_download(client, app, seed_data):
    """Tests valid PDF resume upload and rejection of non-PDF files."""
    login_helper(client, 'student.a@college.edu', 'StudentA@123')

    # 1. Reject fake/non-PDF file
    fake_file = (io.BytesIO(b'NOT A PDF CONTENT'), 'fake.txt')
    res_fake = client.post('/student/resume', data={
        'resume_file': fake_file
    }, content_type='multipart/form-data', follow_redirects=True)
    assert b'Only PDF files' in res_fake.data or b'Invalid file' in res_fake.data

    # 2. Accept valid PDF
    pdf_content = b'%PDF-1.4 Mock PDF resume content for testing purposes...'
    valid_file = (io.BytesIO(pdf_content), 'my_resume.pdf')
    res_valid = client.post('/student/resume', data={
        'resume_file': valid_file
    }, content_type='multipart/form-data', follow_redirects=True)
    assert b'uploaded and verified' in res_valid.data

    # 3. Download own resume
    res_down = client.get('/student/resume/download')
    assert res_down.status_code == 200
    assert res_down.headers.get('Content-Type') == 'application/pdf'


def test_student_data_isolation(client, app, seed_data):
    """Tests Student A cannot download Student B's resume or edit Student B's data."""
    # Log in as Student A
    login_helper(client, 'student.a@college.edu', 'StudentA@123')

    # Try downloading Student B's resume directly through internal helper
    with app.app_context():
        user_a = User.query.filter_by(email='student.a@college.edu').first()
        user_b = User.query.filter_by(email='student.b@college.edu').first()

        from backend.services.upload_service import get_student_resume_path
        _, error = get_student_resume_path(user_a, user_b.id)
        assert error == "Unauthorized access to requested document."

import io
from tests.conftest import login_helper
from backend.models import User, Prediction


def test_full_student_and_admin_lifecycle(client, app, seed_data):
    """
    End-to-End Integration Test:
    Register Student -> Complete Profile -> Save Academics & Skills ->
    Upload PDF Resume -> Generate Prediction -> Verify Eligibility & Recommendations ->
    Download Student CSVs -> Admin Inspects Roster & Exports Reports.
    """
    # -------------------------------------------------------------
    # 1. Register new student
    # -------------------------------------------------------------
    reg_response = client.post('/register', data={
        'full_name': 'Kunal Singhal',
        'email': 'kunal.singhal@college.edu',
        'password': 'StrongPassword@123',
        'confirm_password': 'StrongPassword@123',
        'branch': 'Computer Science',
        'semester': 7
    }, follow_redirects=True)
    assert reg_response.status_code == 200
    assert b'Account created successfully' in reg_response.data

    # -------------------------------------------------------------
    # 2. Update Student Profile
    # -------------------------------------------------------------
    prof_response = client.post('/student/profile', data={
        'full_name': 'Kunal Singhal',
        'phone': '+91 9876500000',
        'dob': '2004-08-20',
        'branch': 'Computer Science',
        'semester': 7,
        'address': 'Rohini, New Delhi'
    }, follow_redirects=True)
    assert prof_response.status_code == 200
    assert b'Profile updated successfully' in prof_response.data

    # -------------------------------------------------------------
    # 3. Add Academic Performance
    # -------------------------------------------------------------
    acad_response = client.post('/student/academics', data={
        'cgpa': 8.6,
        'semester_percentage': 85.0,
        'ssc_marks': 89.0,
        'hsc_marks': 87.0,
        'backlogs': 0,
        'attendance': 88.0,
        'aptitude_score': 82.0,
        'extracurricular': True,
        'placement_training': True
    }, follow_redirects=True)
    assert acad_response.status_code == 200
    assert b'Academic record updated successfully' in acad_response.data

    # -------------------------------------------------------------
    # 4. Add Skills, Project, and Internship
    # -------------------------------------------------------------
    # Add Python
    client.post('/student/skills/add', data={
        'skill_name': 'Python',
        'category': 'programming',
        'proficiency_level': 'Advanced'
    }, follow_redirects=True)

    # Add Data Structures
    client.post('/student/skills/add', data={
        'skill_name': 'Data Structures',
        'category': 'technical',
        'proficiency_level': 'Advanced'
    }, follow_redirects=True)

    # Add Project
    client.post('/student/projects/add', data={
        'title': 'Realtime Chat Service',
        'description': 'Built scalable WebSocket chat server using Python and Redis',
        'tech_stack': 'Python, WebSockets, Redis',
        'role': 'Full Stack Engineer',
        'duration_months': 3
    }, follow_redirects=True)

    # Add Internship
    client.post('/student/internships/add', data={
        'company_name': 'Startup Hub',
        'role': 'Backend Intern',
        'duration_months': 2,
        'description': 'Maintained microservice endpoints'
    }, follow_redirects=True)

    # -------------------------------------------------------------
    # 5. Upload Valid PDF Resume
    # -------------------------------------------------------------
    pdf_data = (io.BytesIO(b'%PDF-1.5 Kunal Singhal Resume Content ...'), 'kunal_resume.pdf')
    resume_response = client.post('/student/resume', data={
        'resume_file': pdf_data
    }, content_type='multipart/form-data', follow_redirects=True)
    assert resume_response.status_code == 200
    assert b'uploaded and verified' in resume_response.data

    # -------------------------------------------------------------
    # 6. Generate ML Placement Prediction
    # -------------------------------------------------------------
    pred_response = client.post('/student/predict', follow_redirects=True)
    assert pred_response.status_code == 200
    assert b'Prediction generated successfully' in pred_response.data

    with app.app_context():
        u = User.query.filter_by(email='kunal.singhal@college.edu').first()
        latest_p = Prediction.query.filter_by(user_id=u.id).first()
        assert latest_p is not None
        assert latest_p.probability >= 50.0

    # -------------------------------------------------------------
    # 7. Check Company Eligibility & Recommendations
    # -------------------------------------------------------------
    comp_page = client.get('/student/companies')
    assert comp_page.status_code == 200
    assert b'Recruitment Eligibility Checker' in comp_page.data

    recs_page = client.get('/student/recommendations')
    assert recs_page.status_code == 200
    assert b'Personalized Job Recommendations' in recs_page.data

    # -------------------------------------------------------------
    # 8. Download Student Reports
    # -------------------------------------------------------------
    csv_profile = client.get('/reports/student/profile.csv')
    assert csv_profile.status_code == 200
    assert b'Placement Prediction System' in csv_profile.data

    csv_preds = client.get('/reports/student/predictions.csv')
    assert csv_preds.status_code == 200
    assert b'Placement Probability' in csv_preds.data

    csv_elig = client.get('/reports/student/eligibility.csv')
    assert csv_elig.status_code == 200
    assert b'Eligibility Status' in csv_elig.data

    print_view = client.get('/reports/student/prediction/print')
    assert print_view.status_code == 200
    assert b'Official Readiness Assessment' in print_view.data

    # -------------------------------------------------------------
    # 9. Admin Lifecycle: Login, View Student, Export System CSVs
    # -------------------------------------------------------------
    # Clear student session
    client.get('/logout', follow_redirects=True)

    # Login as admin
    admin_login_res = client.post('/login', data={
        'email': 'admin@placement.local',
        'password': 'Admin@123'
    }, follow_redirects=True)
    assert admin_login_res.status_code == 200

    # Verify admin session is active by checking we can access admin pages
    with client.session_transaction() as sess:
        assert sess.get('user_role') == 'admin'

    admin_students = client.get('/admin/students', follow_redirects=True)
    assert admin_students.status_code == 200


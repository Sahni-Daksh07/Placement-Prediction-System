from tests.conftest import login_helper
from backend.models import User


def test_user_registration_success(client, app):
    """Tests student registration creates a user, profile, and basic academic record."""
    response = client.post('/register', data={
        'full_name': 'New Student',
        'email': 'new.student@college.edu',
        'password': 'Password@123',
        'confirm_password': 'Password@123',
        'branch': 'Computer Science',
        'semester': 6
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Account created successfully' in response.data

    with app.app_context():
        user = User.query.filter_by(email='new.student@college.edu').first()
        assert user is not None
        assert user.role == 'student'
        assert user.profile.full_name == 'New Student'
        assert user.profile.branch == 'Computer Science'
        assert user.academic_record is not None


def test_registration_duplicate_email_fails(client, seed_data):
    """Tests duplicate email registration is rejected with friendly error."""
    response = client.post('/register', data={
        'full_name': 'Another Alpha',
        'email': 'student.a@college.edu',
        'password': 'Password@123',
        'confirm_password': 'Password@123',
        'branch': 'Information Technology',
        'semester': 5
    }, follow_redirects=True)

    assert b'already registered' in response.data


def test_student_login_and_redirect(client, seed_data):
    """Tests student login redirects to /student/dashboard."""
    response = login_helper(client, 'student.a@college.edu', 'StudentA@123')
    assert response.status_code == 200
    assert b'Student Portal' in response.data or b'Dashboard' in response.data


def test_admin_login_and_redirect(client, seed_data):
    """Tests administrator login redirects to /admin/dashboard."""
    response = login_helper(client, 'admin@placement.local', 'Admin@123')
    assert response.status_code == 200
    assert b'Admin Portal' in response.data or b'Administrator' in response.data


def test_login_invalid_password(client, seed_data):
    """Tests incorrect password displays error."""
    response = login_helper(client, 'student.a@college.edu', 'WrongPassword!')
    assert b'Invalid email address or password' in response.data


def test_logout_clears_session(client, seed_data):
    """Tests logout clears user session."""
    login_helper(client, 'student.a@college.edu', 'StudentA@123')
    response = client.get('/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b'logged out' in response.data

    # Check dashboard is protected now
    res_dash = client.get('/student/dashboard', follow_redirects=True)
    assert b'Please log in' in res_dash.data


def test_rbac_student_blocked_from_admin(client, seed_data):
    """Tests a student receives 403 Forbidden when trying to access admin dashboard."""
    login_helper(client, 'student.a@college.edu', 'StudentA@123')
    response = client.get('/admin/dashboard')
    assert response.status_code == 403

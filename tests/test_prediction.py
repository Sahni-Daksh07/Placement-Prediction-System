from tests.conftest import login_helper
from backend.models import User, Prediction


def test_prediction_generation(client, app, seed_data):
    """Tests ML placement prediction generation for complete student profile."""
    login_helper(client, 'student.a@college.edu', 'StudentA@123')

    response = client.post('/student/predict', follow_redirects=True)
    assert response.status_code == 200
    assert b'Prediction generated successfully' in response.data

    with app.app_context():
        u = User.query.filter_by(email='student.a@college.edu').first()
        pred = Prediction.query.filter_by(user_id=u.id).order_by(Prediction.created_at.desc()).first()

        assert pred is not None
        assert 0.0 <= pred.probability <= 100.0
        assert pred.readiness_level in ['Low', 'Moderate', 'High', 'Excellent']
        assert len(pred.recommended_role) > 0
        assert len(pred.strengths) > 0
        assert len(pred.improvements) > 0


def test_prediction_requires_complete_profile(client, app):
    """Tests prediction is prevented if profile/academics is missing."""
    # Register bare student
    client.post('/register', data={
        'full_name': 'Incomplete Student',
        'email': 'incomplete@college.edu',
        'password': 'Password@123',
        'confirm_password': 'Password@123',
        'branch': 'Civil Engineering',
        'semester': 6
    }, follow_redirects=True)

    # Attempt prediction without academic records/skills
    response = client.post('/student/predict', follow_redirects=True)
    assert b'Please complete your profile' in response.data or b'Incomplete' in response.data

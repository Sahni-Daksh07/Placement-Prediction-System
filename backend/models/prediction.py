import json
from datetime import datetime
from backend.models import db


class Prediction(db.Model):
    __tablename__ = 'predictions'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    probability = db.Column(db.Float, nullable=False)  # 0.0 to 100.0
    readiness_level = db.Column(db.String(30), nullable=False)  # Low, Moderate, High, Excellent
    recommended_role = db.Column(db.String(120), nullable=False)
    
    # Store feature vector snapshot, strengths, and improvement suggestions as JSON strings
    features_json = db.Column(db.Text, nullable=True)
    strengths_json = db.Column(db.Text, nullable=True)
    improvements_json = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)

    @property
    def features(self):
        try:
            return json.loads(self.features_json) if self.features_json else {}
        except Exception:
            return {}

    @property
    def strengths(self):
        try:
            return json.loads(self.strengths_json) if self.strengths_json else []
        except Exception:
            return []

    @property
    def improvements(self):
        try:
            return json.loads(self.improvements_json) if self.improvements_json else []
        except Exception:
            return []

    @property
    def badge_class(self):
        mapping = {
            'Low': 'danger',
            'Moderate': 'warning',
            'High': 'info',
            'Excellent': 'success'
        }
        return mapping.get(self.readiness_level, 'secondary')

    def __repr__(self):
        return f'<Prediction User:{self.user_id} Prob:{self.probability:.1f}% Level:{self.readiness_level}>'


class Notification(db.Model):
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(30), default='info')  # info, warning, success, danger
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    link = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<Notification User:{self.user_id} Title:{self.title} Read:{self.is_read}>'

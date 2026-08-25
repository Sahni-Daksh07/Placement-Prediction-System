from datetime import datetime
from backend.models import db, bcrypt


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')  # 'student' or 'admin'
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime, nullable=True)

    # Relationships
    profile = db.relationship('StudentProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    academic_record = db.relationship('AcademicRecord', backref='user', uselist=False, cascade='all, delete-orphan')
    skills = db.relationship('StudentSkill', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    certifications = db.relationship('Certification', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    internships = db.relationship('Internship', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    projects = db.relationship('Project', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    resume = db.relationship('Resume', backref='user', uselist=False, cascade='all, delete-orphan')
    predictions = db.relationship('Prediction', backref='user', lazy='dynamic', cascade='all, delete-orphan', order_by='desc(Prediction.created_at)')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic', cascade='all, delete-orphan', order_by='desc(Notification.created_at)')
    audit_logs = db.relationship('AuditLog', backref='admin_user', lazy='dynamic', foreign_keys='AuditLog.admin_id')

    def set_password(self, password):
        """Hashes the password using bcrypt."""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        """Verifies password against stored hash."""
        return bcrypt.check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def is_student(self):
        return self.role == 'student'

    def __repr__(self):
        return f'<User {self.email} ({self.role})>'


class StudentProfile(db.Model):
    __tablename__ = 'student_profiles'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    dob = db.Column(db.Date, nullable=True)
    address = db.Column(db.Text, nullable=True)
    branch = db.Column(db.String(50), nullable=False, default='Computer Science')
    semester = db.Column(db.Integer, nullable=False, default=6)
    profile_picture = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def calculate_completion_percentage(self):
        """Calculates profile completion percentage based on all profile domains."""
        score = 0
        total_weight = 100

        # Basic profile fields (20 pts)
        if self.full_name: score += 5
        if self.phone: score += 5
        if self.branch: score += 5
        if self.semester: score += 5

        # Academic records (30 pts)
        ar = self.user.academic_record
        if ar:
            if ar.cgpa is not None: score += 10
            if ar.aptitude_score is not None: score += 8
            if ar.attendance is not None: score += 6
            if ar.semester_percentage is not None: score += 6

        # Skills (20 pts)
        skills_count = self.user.skills.count()
        if skills_count >= 5: score += 20
        elif skills_count >= 3: score += 14
        elif skills_count >= 1: score += 8

        # Projects & Internships (15 pts)
        proj_count = self.user.projects.count()
        intern_count = self.user.internships.count()
        if proj_count >= 2 or intern_count >= 1: score += 15
        elif proj_count >= 1: score += 10

        # Resume (15 pts)
        if self.user.resume: score += 15

        return min(score, total_weight)

    def is_prediction_ready(self):
        """Returns True if minimum required data for ML prediction is complete."""
        ar = self.user.academic_record
        has_academic = ar and ar.cgpa is not None and ar.aptitude_score is not None
        has_skills = self.user.skills.count() >= 1
        return bool(self.full_name and self.branch and has_academic and has_skills)

    def __repr__(self):
        return f'<StudentProfile {self.full_name} ({self.branch})>'


class ContactMessage(db.Model):
    __tablename__ = 'contact_messages'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<ContactMessage {self.email}: {self.subject}>'


class AuditLog(db.Model):
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    action_type = db.Column(db.String(50), nullable=False)  # CREATE, UPDATE, DELETE, STATUS_CHANGE, EXPORT, LOGIN
    entity_name = db.Column(db.String(50), nullable=False)  # Student, Company, Prediction, Report
    entity_id = db.Column(db.String(50), nullable=True)
    description = db.Column(db.Text, nullable=False)
    ip_address = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)

    def __repr__(self):
        return f'<AuditLog {self.action_type} on {self.entity_name} at {self.created_at}>'

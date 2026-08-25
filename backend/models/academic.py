from datetime import datetime
from backend.models import db


class AcademicRecord(db.Model):
    __tablename__ = 'academic_records'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    cgpa = db.Column(db.Float, nullable=False, default=0.0)  # 0.0 to 10.0
    semester_percentage = db.Column(db.Float, nullable=True, default=0.0)  # 0 to 100
    ssc_marks = db.Column(db.Float, nullable=True, default=0.0)  # 10th marks %
    hsc_marks = db.Column(db.Float, nullable=True, default=0.0)  # 12th marks %
    backlogs = db.Column(db.Integer, nullable=False, default=0)
    attendance = db.Column(db.Float, nullable=False, default=75.0)  # 0 to 100
    aptitude_score = db.Column(db.Float, nullable=False, default=50.0)  # 0 to 100
    extracurricular = db.Column(db.Boolean, default=False)
    placement_training = db.Column(db.Boolean, default=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<AcademicRecord User:{self.user_id} CGPA:{self.cgpa} Backlogs:{self.backlogs}>'


class Skill(db.Model):
    __tablename__ = 'skills'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(80), unique=True, nullable=False, index=True)
    category = db.Column(db.String(40), nullable=False, default='technical')  # programming, technical, soft, tool
    description = db.Column(db.String(255), nullable=True)

    # Relationships
    student_skills = db.relationship('StudentSkill', backref='skill', cascade='all, delete-orphan')
    company_requirements = db.relationship('CompanyRequiredSkill', backref='skill', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Skill {self.name} ({self.category})>'


class StudentSkill(db.Model):
    __tablename__ = 'student_skills'
    __table_args__ = (
        db.UniqueConstraint('user_id', 'skill_id', name='uq_user_skill'),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    proficiency_level = db.Column(db.String(30), default='Intermediate')  # Beginner, Intermediate, Advanced, Expert
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<StudentSkill User:{self.user_id} Skill:{self.skill_id} ({self.proficiency_level})>'


class Certification(db.Model):
    __tablename__ = 'certifications'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    issuing_organization = db.Column(db.String(120), nullable=False)
    issue_date = db.Column(db.Date, nullable=True)
    credential_id = db.Column(db.String(100), nullable=True)
    credential_url = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<Certification {self.name} by {self.issuing_organization}>'


class Internship(db.Model):
    __tablename__ = 'internships'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    company_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(100), nullable=False)
    duration_months = db.Column(db.Integer, default=1)
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<Internship {self.role} at {self.company_name}>'


class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    tech_stack = db.Column(db.String(255), nullable=True)
    role = db.Column(db.String(100), nullable=True)
    duration_months = db.Column(db.Integer, default=1)
    project_url = db.Column(db.String(255), nullable=True)
    github_url = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<Project {self.title}>'


class Resume(db.Model):
    __tablename__ = 'resumes'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)  # in bytes
    mime_type = db.Column(db.String(50), default='application/pdf')
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<Resume User:{self.user_id} File:{self.filename}>'

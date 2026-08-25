import json
from datetime import datetime
from backend.models import db


class Company(db.Model):
    __tablename__ = 'companies'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(150), unique=True, nullable=False, index=True)
    logo_path = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=True)
    website = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    criteria = db.relationship('CompanyEligibilityCriteria', backref='company', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Company {self.name} (Active:{self.is_active})>'


class CompanyEligibilityCriteria(db.Model):
    __tablename__ = 'company_eligibility_criteria'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    job_role = db.Column(db.String(120), nullable=False)
    package_range = db.Column(db.String(50), nullable=False, default='6 - 10 LPA')  # e.g., "8 - 14 LPA"
    min_cgpa = db.Column(db.Float, nullable=False, default=6.5)
    max_backlogs = db.Column(db.Integer, nullable=False, default=0)
    min_attendance = db.Column(db.Float, nullable=False, default=70.0)
    min_aptitude = db.Column(db.Float, nullable=False, default=60.0)
    
    # Store eligible branches as JSON list e.g., ["Computer Science", "Information Technology", "Electronics"]
    eligible_branches_raw = db.Column(db.Text, nullable=False, default='["Computer Science", "Information Technology"]')
    application_deadline = db.Column(db.Date, nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    required_skills = db.relationship('CompanyRequiredSkill', backref='criteria', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def eligible_branches(self):
        try:
            return json.loads(self.eligible_branches_raw) if self.eligible_branches_raw else []
        except Exception:
            return [b.strip() for b in self.eligible_branches_raw.split(',') if b.strip()]

    @eligible_branches.setter
    def eligible_branches(self, branch_list):
        if isinstance(branch_list, list):
            self.eligible_branches_raw = json.dumps(branch_list)
        else:
            self.eligible_branches_raw = json.dumps([branch_list])

    def __repr__(self):
        return f'<Criteria CompanyID:{self.company_id} Role:{self.job_role} MinCGPA:{self.min_cgpa}>'


class CompanyRequiredSkill(db.Model):
    __tablename__ = 'company_required_skills'
    __table_args__ = (
        db.UniqueConstraint('criteria_id', 'skill_id', name='uq_criteria_skill'),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    criteria_id = db.Column(db.Integer, db.ForeignKey('company_eligibility_criteria.id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    is_mandatory = db.Column(db.Boolean, default=True, nullable=False)

    def __repr__(self):
        return f'<RequiredSkill Criteria:{self.criteria_id} Skill:{self.skill_id} Mandatory:{self.is_mandatory}>'

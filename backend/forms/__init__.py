from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    BooleanField,
    SelectField,
    IntegerField,
    FloatField,
    TextAreaField,
    DateField,
    FileField,
    SelectMultipleField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    InputRequired,
    Email,
    Length,
    EqualTo,
    NumberRange,
    Optional,
    URL
)
from flask_wtf.file import FileRequired, FileAllowed


class RegistrationForm(FlaskForm):
    full_name = StringField('Full Name', validators=[
        DataRequired(message='Full Name is required'),
        Length(min=3, max=100, message='Name must be between 3 and 100 characters')
    ])
    email = StringField('Email Address', validators=[
        DataRequired(message='Email address is required'),
        Email(message='Please provide a valid email address', check_deliverability=False),
        Length(max=120)
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required'),
        Length(min=8, message='Password must be at least 8 characters long')
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(message='Please confirm your password'),
        EqualTo('password', message='Passwords must match')
    ])
    branch = SelectField('Branch of Engineering', choices=[
        ('Computer Science', 'Computer Science and Engineering (CSE)'),
        ('Information Technology', 'Information Technology (IT)'),
        ('Electronics and Communication', 'Electronics and Communication (ECE)'),
        ('Electrical Engineering', 'Electrical Engineering (EE)'),
        ('Mechanical Engineering', 'Mechanical Engineering (ME)'),
        ('Civil Engineering', 'Civil Engineering (CE)'),
        ('Artificial Intelligence & Data Science', 'Artificial Intelligence & Data Science (AI & DS)')
    ], validators=[DataRequired()])
    semester = SelectField('Current Semester', choices=[
        (1, 'Semester 1'),
        (2, 'Semester 2'),
        (3, 'Semester 3'),
        (4, 'Semester 4'),
        (5, 'Semester 5'),
        (6, 'Semester 6'),
        (7, 'Semester 7'),
        (8, 'Semester 8')
    ], coerce=int, validators=[DataRequired()])
    submit = SubmitField('Create Account')


class LoginForm(FlaskForm):
    email = StringField('Email Address', validators=[
        DataRequired(message='Please enter your registered email address'),
        Email(message='Invalid email format', check_deliverability=False)
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message='Please enter your password')
    ])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')


class ContactForm(FlaskForm):
    name = StringField('Your Name', validators=[
        DataRequired(message='Name is required'),
        Length(min=2, max=100)
    ])
    email = StringField('Your Email', validators=[
        DataRequired(message='Email is required'),
        Email(message='Invalid email address', check_deliverability=False)
    ])
    subject = StringField('Subject', validators=[
        DataRequired(message='Subject is required'),
        Length(min=4, max=200)
    ])
    message = TextAreaField('Message', validators=[
        DataRequired(message='Message cannot be empty'),
        Length(min=10, max=2000, message='Message must be at least 10 characters long')
    ])
    submit = SubmitField('Send Inquiry')


class StudentProfileForm(FlaskForm):
    full_name = StringField('Full Name', validators=[
        DataRequired(),
        Length(min=3, max=100)
    ])
    phone = StringField('Phone Number', validators=[
        Optional(),
        Length(min=10, max=15, message='Valid 10-15 digit phone number required')
    ])
    dob = DateField('Date of Birth', validators=[Optional()], format='%Y-%m-%d')
    branch = SelectField('Branch', choices=[
        ('Computer Science', 'Computer Science and Engineering (CSE)'),
        ('Information Technology', 'Information Technology (IT)'),
        ('Electronics and Communication', 'Electronics and Communication (ECE)'),
        ('Electrical Engineering', 'Electrical Engineering (EE)'),
        ('Mechanical Engineering', 'Mechanical Engineering (ME)'),
        ('Civil Engineering', 'Civil Engineering (CE)'),
        ('Artificial Intelligence & Data Science', 'Artificial Intelligence & Data Science (AI & DS)')
    ], validators=[DataRequired()])
    semester = SelectField('Current Semester', choices=[(i, f'Semester {i}') for i in range(1, 9)], coerce=int, validators=[DataRequired()])
    address = TextAreaField('Address', validators=[Optional(), Length(max=500)])
    submit = SubmitField('Save Profile Details')


class AcademicRecordForm(FlaskForm):
    cgpa = FloatField('Current CGPA (0.0 to 10.0)', validators=[
        DataRequired(message='CGPA is required'),
        NumberRange(min=0.0, max=10.0, message='CGPA must be between 0.0 and 10.0')
    ])
    semester_percentage = FloatField('Current Semester Percentage (0 to 100%)', validators=[
        Optional(),
        NumberRange(min=0.0, max=100.0, message='Percentage must be between 0 and 100')
    ])
    ssc_marks = FloatField('10th Standard / SSC Percentage (0 to 100%)', validators=[
        Optional(),
        NumberRange(min=0.0, max=100.0, message='SSC percentage must be between 0 and 100')
    ])
    hsc_marks = FloatField('12th Standard / HSC / Diploma Percentage (0 to 100%)', validators=[
        Optional(),
        NumberRange(min=0.0, max=100.0, message='HSC percentage must be between 0 and 100')
    ])
    backlogs = IntegerField('Number of Active Backlogs', validators=[
        InputRequired(message='Active backlogs count is required (enter 0 if none)'),
        NumberRange(min=0, max=20, message='Backlogs count must be >= 0')
    ])
    attendance = FloatField('Overall Attendance Percentage (0 to 100%)', validators=[
        DataRequired(message='Attendance percentage is required'),
        NumberRange(min=0.0, max=100.0, message='Attendance must be between 0 and 100%')
    ])
    aptitude_score = FloatField('Aptitude Assessment Score (0 to 100)', validators=[
        DataRequired(message='Aptitude score is required'),
        NumberRange(min=0.0, max=100.0, message='Aptitude score must be between 0 and 100')
    ])
    extracurricular = BooleanField('Participated in Extracurricular Activities / Clubs / Sports')
    placement_training = BooleanField('Attended Campus Placement Training / CRT Modules')
    submit = SubmitField('Save Academic Record')


class AddSkillForm(FlaskForm):
    skill_name = StringField('Skill / Technology Name', validators=[
        DataRequired(message='Skill name is required'),
        Length(min=1, max=80)
    ])
    category = SelectField('Category', choices=[
        ('programming', 'Programming Language'),
        ('technical', 'Technical / Framework / Library'),
        ('tool', 'Database / Cloud / DevOps Tool'),
        ('soft', 'Soft Skill / Interpersonal')
    ], validators=[DataRequired()])
    proficiency_level = SelectField('Proficiency Level', choices=[
        ('Beginner', 'Beginner (Basic understanding)'),
        ('Intermediate', 'Intermediate (Hands-on experience)'),
        ('Advanced', 'Advanced (Proficient / Production ready)'),
        ('Expert', 'Expert (Comprehensive mastery)')
    ], default='Intermediate', validators=[DataRequired()])
    submit = SubmitField('Add Skill')


class CertificationForm(FlaskForm):
    name = StringField('Certification Title', validators=[
        DataRequired(message='Certification name is required'),
        Length(min=3, max=150)
    ])
    issuing_organization = StringField('Issuing Organization (e.g. AWS, Coursera, Google, Oracle)', validators=[
        DataRequired(),
        Length(min=2, max=120)
    ])
    issue_date = DateField('Issue Date', validators=[Optional()], format='%Y-%m-%d')
    credential_id = StringField('Credential ID / License Number', validators=[Optional(), Length(max=100)])
    credential_url = StringField('Verification URL', validators=[Optional(), Length(max=255)])
    submit = SubmitField('Add Certification')


class InternshipForm(FlaskForm):
    company_name = StringField('Organization / Company Name', validators=[
        DataRequired(message='Company name is required'),
        Length(min=2, max=120)
    ])
    role = StringField('Role / Title (e.g. Software Engineering Intern)', validators=[
        DataRequired(),
        Length(min=2, max=100)
    ])
    duration_months = IntegerField('Duration in Months', validators=[
        DataRequired(),
        NumberRange(min=1, max=36, message='Duration must be between 1 and 36 months')
    ])
    start_date = DateField('Start Date', validators=[Optional()], format='%Y-%m-%d')
    end_date = DateField('End Date', validators=[Optional()], format='%Y-%m-%d')
    description = TextAreaField('Key Responsibilities and Deliverables', validators=[
        Optional(),
        Length(max=1000)
    ])
    submit = SubmitField('Save Internship')


class ProjectForm(FlaskForm):
    title = StringField('Project Title', validators=[
        DataRequired(message='Project title is required'),
        Length(min=3, max=150)
    ])
    description = TextAreaField('Project Description & Impact', validators=[
        DataRequired(message='Description is required'),
        Length(min=10, max=2000)
    ])
    tech_stack = StringField('Technologies / Frameworks Used (e.g. Python, Flask, React, MySQL)', validators=[
        DataRequired(),
        Length(max=255)
    ])
    role = StringField('Your Role in Project (e.g. Full Stack Developer, Team Lead)', validators=[
        Optional(),
        Length(max=100)
    ])
    duration_months = IntegerField('Duration (Months)', validators=[
        Optional(),
        NumberRange(min=1, max=36)
    ])
    project_url = StringField('Live Demo / Website URL', validators=[Optional(), Length(max=255)])
    github_url = StringField('GitHub Repository URL', validators=[Optional(), Length(max=255)])
    submit = SubmitField('Save Project')


class ResumeUploadForm(FlaskForm):
    resume_file = FileField('Upload PDF Resume (Max 5MB)', validators=[
        FileRequired(message='Please choose a PDF file to upload'),
        FileAllowed(['pdf'], message='Only PDF files (.pdf) are allowed')
    ])
    submit = SubmitField('Upload Resume')


class CompanyForm(FlaskForm):
    name = StringField('Company Name', validators=[
        DataRequired(message='Company name is required'),
        Length(min=2, max=150)
    ])
    website = StringField('Company Website', validators=[Optional(), Length(max=255)])
    description = TextAreaField('Company Overview', validators=[Optional(), Length(max=1000)])
    is_active = BooleanField('Active for Campus Recruitment', default=True)

    # Eligibility Criteria Fields
    job_role = StringField('Job Role / Title', validators=[
        DataRequired(message='Job role is required'),
        Length(min=2, max=120)
    ])
    package_range = StringField('Salary Package Range (e.g. 8 - 14 LPA)', validators=[
        DataRequired(),
        Length(max=50)
    ])
    min_cgpa = FloatField('Minimum CGPA', validators=[
        DataRequired(),
        NumberRange(min=0.0, max=10.0)
    ], default=6.5)
    max_backlogs = IntegerField('Maximum Allowed Backlogs', validators=[
        DataRequired(),
        NumberRange(min=0, max=10)
    ], default=0)
    min_attendance = FloatField('Minimum Attendance Percentage', validators=[
        Optional(),
        NumberRange(min=0.0, max=100.0)
    ], default=70.0)
    min_aptitude = FloatField('Minimum Aptitude Score', validators=[
        Optional(),
        NumberRange(min=0.0, max=100.0)
    ], default=60.0)
    eligible_branches = SelectMultipleField('Eligible Engineering Branches', choices=[
        ('Computer Science', 'Computer Science and Engineering (CSE)'),
        ('Information Technology', 'Information Technology (IT)'),
        ('Electronics and Communication', 'Electronics and Communication (ECE)'),
        ('Electrical Engineering', 'Electrical Engineering (EE)'),
        ('Mechanical Engineering', 'Mechanical Engineering (ME)'),
        ('Civil Engineering', 'Civil Engineering (CE)'),
        ('Artificial Intelligence & Data Science', 'Artificial Intelligence & Data Science (AI & DS)')
    ], validators=[DataRequired(message='Please select at least one eligible branch')])
    required_skills_input = StringField('Required Skills (comma-separated, e.g. Python, SQL, React, DSA)', validators=[
        Optional(),
        Length(max=300)
    ])
    application_deadline = DateField('Application Deadline', validators=[Optional()], format='%Y-%m-%d')
    submit = SubmitField('Save Company & Criteria')

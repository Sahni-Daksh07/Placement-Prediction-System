"""
Database Seeder Script for Placement Prediction System.
Populates the database with 1 Administrator, 12 realistic Students, 10 Companies with diverse criteria,
Skills catalog, Academic Records, Projects, Internships, Certifications, and Historical Predictions.
"""

import os
import json
from datetime import datetime, date, timedelta
from app import create_app
from backend.models import (
    db,
    User,
    StudentProfile,
    AcademicRecord,
    Skill,
    StudentSkill,
    Certification,
    Internship,
    Project,
    Company,
    CompanyEligibilityCriteria,
    CompanyRequiredSkill,
    Prediction,
    Notification,
    ContactMessage,
    AuditLog
)

def seed_all():
    print("Beginning database seeding...")

    # 1. Clear existing records cleanly
    db.drop_all()
    db.create_all()
    print("Database tables created fresh.")

    # 2. Seed Skills Catalog
    skills_data = [
        # Programming Languages
        ('Python', 'programming', 'High-level general-purpose language used in ML, backend, and scripting'),
        ('Java', 'programming', 'Enterprise object-oriented programming language'),
        ('C++', 'programming', 'Systems, competitive programming, and high-performance language'),
        ('JavaScript', 'programming', 'Core web scripting language for frontend and full-stack'),
        ('TypeScript', 'programming', 'Typed superset of JavaScript'),
        ('C', 'programming', 'Low-level systems programming language'),
        
        # Technical & Frameworks
        ('Data Structures', 'technical', 'Core computer science fundamentals: Trees, Graphs, HashMaps'),
        ('Algorithms', 'technical', 'Dynamic Programming, Graph Theory, Sorting, Divide & Conquer'),
        ('React', 'technical', 'Declarative component-based frontend library'),
        ('Node.js', 'technical', 'Asynchronous event-driven JavaScript runtime'),
        ('Flask', 'technical', 'Lightweight Python WSGI web framework'),
        ('Django', 'technical', 'Batteries-included Python web framework'),
        ('Machine Learning', 'technical', 'Supervised, unsupervised algorithms and predictive modeling'),
        ('Deep Learning', 'technical', 'Neural networks, PyTorch, and TensorFlow'),
        ('SQL', 'technical', 'Relational database query language'),
        ('MongoDB', 'technical', 'Document-oriented NoSQL database'),
        ('REST APIs', 'technical', 'Representational state transfer web service architecture'),
        
        # Tools & Cloud
        ('Docker', 'tool', 'Containerization and container runtime engine'),
        ('Kubernetes', 'tool', 'Container orchestration and cluster management'),
        ('AWS', 'tool', 'Amazon Web Services cloud computing suite'),
        ('Git', 'tool', 'Distributed version control system'),
        ('Linux', 'tool', 'Unix-like operating system command line and kernel'),
        ('PowerBI', 'tool', 'Business intelligence and interactive data visualization tool'),
        
        # Soft Skills
        ('Communication', 'soft', 'Verbal and written articulation in technical & professional contexts'),
        ('Problem Solving', 'soft', 'Analytical breakdown of complex ambiguous challenges'),
        ('Team Collaboration', 'soft', 'Working effectively across cross-functional engineering teams'),
        ('Leadership', 'soft', 'Initiative and team mentoring capabilities')
    ]

    skill_objs = {}
    for name, cat, desc in skills_data:
        s = Skill(name=name, category=cat, description=desc)
        db.session.add(s)
        skill_objs[name] = s

    db.session.flush()
    print(f"Seeded {len(skill_objs)} skills in catalog.")

    # 3. Seed Administrator Account
    admin_user = User(
        email='admin@placement.com',
        role='admin',
        is_active=True
    )
    admin_user.set_password('Admin@123')
    db.session.add(admin_user)
    db.session.flush()

    admin_log = AuditLog(
        admin_id=admin_user.id,
        action_type='CREATE',
        entity_name='System',
        description='System initialized with seed database parameters.',
        ip_address='127.0.0.1'
    )
    db.session.add(admin_log)
    print("Seeded Administrator: admin@placement.com / Admin@123")

    # 4. Seed Companies and Recruitment Criteria
    companies_data = [
        {
            'name': 'Google India',
            'website': 'https://careers.google.com',
            'description': 'Global technology leader specializing in search, cloud, AI, and operating systems.',
            'role': 'Software Development Engineer (SDE)',
            'package': '24 - 32 LPA',
            'min_cgpa': 8.5,
            'max_backlogs': 0,
            'min_att': 75.0,
            'min_apt': 85.0,
            'branches': ['Computer Science', 'Information Technology', 'Artificial Intelligence & Data Science'],
            'skills': ['Data Structures', 'Algorithms', 'Python', 'C++', 'System Design'],
            'deadline': date.today() + timedelta(days=45)
        },
        {
            'name': 'Microsoft Corporation',
            'website': 'https://careers.microsoft.com',
            'description': 'Pioneer in operating systems, enterprise software, Azure cloud, and developer platforms.',
            'role': 'Cloud Solutions Engineer',
            'package': '18 - 26 LPA',
            'min_cgpa': 8.0,
            'max_backlogs': 0,
            'min_att': 70.0,
            'min_apt': 80.0,
            'branches': ['Computer Science', 'Information Technology', 'Electronics and Communication'],
            'skills': ['Java', 'Algorithms', 'AWS', 'Docker', 'Linux'],
            'deadline': date.today() + timedelta(days=30)
        },
        {
            'name': 'Amazon Web Services (AWS)',
            'website': 'https://amazon.jobs',
            'description': 'Leading cloud infrastructure provider and e-commerce technology powerhouse.',
            'role': 'SDE-1 (Backend Systems)',
            'package': '16 - 22 LPA',
            'min_cgpa': 7.5,
            'max_backlogs': 0,
            'min_att': 70.0,
            'min_apt': 75.0,
            'branches': ['Computer Science', 'Information Technology', 'Electronics and Communication', 'Artificial Intelligence & Data Science'],
            'skills': ['Java', 'Data Structures', 'SQL', 'AWS', 'REST APIs'],
            'deadline': date.today() + timedelta(days=25)
        },
        {
            'name': 'Tata Consultancy Services (TCS)',
            'website': 'https://www.tcs.com/careers',
            'description': 'Global IT consulting leader with Digital and Ninja engineering career tracks.',
            'role': 'TCS Digital Engineer',
            'package': '7.5 - 9.5 LPA',
            'min_cgpa': 6.5,
            'max_backlogs': 1,
            'min_att': 65.0,
            'min_apt': 60.0,
            'branches': ['Computer Science', 'Information Technology', 'Electronics and Communication', 'Electrical Engineering', 'Mechanical Engineering', 'Civil Engineering'],
            'skills': ['Python', 'SQL', 'Java', 'Problem Solving'],
            'deadline': date.today() + timedelta(days=60)
        },
        {
            'name': 'Infosys Limited',
            'website': 'https://www.infosys.com/careers',
            'description': 'Next-generation digital services and consulting powerhouse.',
            'role': 'Specialist Programmer (Power Programmer)',
            'package': '8.0 - 11.0 LPA',
            'min_cgpa': 7.0,
            'max_backlogs': 0,
            'min_att': 70.0,
            'min_apt': 70.0,
            'branches': ['Computer Science', 'Information Technology', 'Electronics and Communication', 'Artificial Intelligence & Data Science'],
            'skills': ['Python', 'Data Structures', 'React', 'SQL'],
            'deadline': date.today() + timedelta(days=40)
        },
        {
            'name': 'Deloitte USI',
            'website': 'https://www2.deloitte.com/careers',
            'description': 'Multinational professional services firm driving digital transformation & analytics.',
            'role': 'Technology Consulting Analyst',
            'package': '8.5 - 12 LPA',
            'min_cgpa': 6.8,
            'max_backlogs': 0,
            'min_att': 70.0,
            'min_apt': 75.0,
            'branches': ['Computer Science', 'Information Technology', 'Electronics and Communication', 'Electrical Engineering', 'Mechanical Engineering', 'Civil Engineering'],
            'skills': ['SQL', 'PowerBI', 'Communication', 'Problem Solving'],
            'deadline': date.today() + timedelta(days=20)
        },
        {
            'name': 'Wipro Technologies',
            'website': 'https://careers.wipro.com',
            'description': 'Leading technology services and consulting company.',
            'role': 'Turbo Full Stack Developer',
            'package': '6.5 - 8.5 LPA',
            'min_cgpa': 6.2,
            'max_backlogs': 1,
            'min_att': 65.0,
            'min_apt': 60.0,
            'branches': ['Computer Science', 'Information Technology', 'Electronics and Communication', 'Electrical Engineering'],
            'skills': ['JavaScript', 'React', 'Node.js', 'SQL'],
            'deadline': date.today() + timedelta(days=50)
        },
        {
            'name': 'Accenture Technology',
            'website': 'https://www.accenture.com/careers',
            'description': 'Global professional services company with leading capabilities in digital, cloud, and security.',
            'role': 'Associate Software Engineer (ASE)',
            'package': '6.0 - 8.0 LPA',
            'min_cgpa': 6.5,
            'max_backlogs': 0,
            'min_att': 70.0,
            'min_apt': 65.0,
            'branches': ['Computer Science', 'Information Technology', 'Electronics and Communication', 'Electrical Engineering', 'Mechanical Engineering', 'Civil Engineering'],
            'skills': ['Java', 'SQL', 'Communication', 'Team Collaboration'],
            'deadline': date.today() + timedelta(days=35)
        },
        {
            'name': 'Cisco Systems',
            'website': 'https://jobs.cisco.com',
            'description': 'Worldwide leader in networking, cybersecurity, and cloud connectivity.',
            'role': 'Network Software Engineer',
            'package': '15 - 20 LPA',
            'min_cgpa': 7.8,
            'max_backlogs': 0,
            'min_att': 75.0,
            'min_apt': 80.0,
            'branches': ['Computer Science', 'Information Technology', 'Electronics and Communication'],
            'skills': ['Python', 'C++', 'Linux', 'Docker', 'REST APIs'],
            'deadline': date.today() + timedelta(days=30)
        },
        {
            'name': 'Adobe Systems',
            'website': 'https://www.adobe.com/careers',
            'description': 'Global leader in digital media and digital marketing software.',
            'role': 'Member Technical Staff (Frontend)',
            'package': '20 - 28 LPA',
            'min_cgpa': 8.2,
            'max_backlogs': 0,
            'min_att': 75.0,
            'min_apt': 85.0,
            'branches': ['Computer Science', 'Information Technology', 'Artificial Intelligence & Data Science'],
            'skills': ['JavaScript', 'TypeScript', 'React', 'Data Structures', 'Algorithms'],
            'deadline': date.today() + timedelta(days=40)
        }
    ]

    for c_data in companies_data:
        comp = Company(
            name=c_data['name'],
            website=c_data['website'],
            description=c_data['description'],
            is_active=True
        )
        db.session.add(comp)
        db.session.flush()

        crit = CompanyEligibilityCriteria(
            company_id=comp.id,
            job_role=c_data['role'],
            package_range=c_data['package'],
            min_cgpa=c_data['min_cgpa'],
            max_backlogs=c_data['max_backlogs'],
            min_attendance=c_data['min_att'],
            min_aptitude=c_data['min_apt'],
            eligible_branches=c_data['branches'],
            application_deadline=c_data['deadline'],
            is_active=True
        )
        db.session.add(crit)
        db.session.flush()

        for s_name in c_data['skills']:
            if s_name in skill_objs:
                req_s = CompanyRequiredSkill(
                    criteria_id=crit.id,
                    skill_id=skill_objs[s_name].id,
                    is_mandatory=True
                )
                db.session.add(req_s)

    db.session.flush()
    print(f"Seeded {len(companies_data)} companies and eligibility criteria rules.")

    # 5. Seed 12 Realistic Students with diverse profiles, scores, and predictions
    students_data = [
        {
            'name': 'Aarav Sharma',
            'email': 'aarav.sharma@college.edu',
            'branch': 'Computer Science',
            'semester': 7,
            'phone': '+91 9876543210',
            'cgpa': 9.2,
            'backlogs': 0,
            'aptitude': 92.0,
            'attendance': 90.0,
            'ssc': 94.0,
            'hsc': 92.5,
            'skills': [('Python', 'Expert'), ('Data Structures', 'Advanced'), ('Algorithms', 'Advanced'), ('SQL', 'Advanced'), ('Docker', 'Intermediate'), ('Communication', 'Advanced')],
            'projects': [
                ('Distributed Task Scheduler', 'Built a fault-tolerant job scheduler using Python, Redis, and Docker', 'Python, Redis, Docker', 'Backend Lead', 3),
                ('AI Code Reviewer', 'Implemented automated static analysis tool using LLMs and AST parsing', 'Python, FastAPI, React', 'Full Stack Developer', 4)
            ],
            'internships': [
                ('Amazon Web Services', 'SDE Intern', 3, 'Developed asynchronous event pipeline on AWS Lambda & SQS')
            ],
            'certs': [
                ('AWS Certified Cloud Practitioner', 'Amazon Web Services', date(2025, 4, 15))
            ]
        },
        {
            'name': 'Ananya Patel',
            'email': 'ananya.patel@college.edu',
            'branch': 'Information Technology',
            'semester': 7,
            'phone': '+91 9811223344',
            'cgpa': 8.7,
            'backlogs': 0,
            'aptitude': 88.0,
            'attendance': 85.0,
            'ssc': 90.0,
            'hsc': 89.0,
            'skills': [('JavaScript', 'Advanced'), ('TypeScript', 'Intermediate'), ('React', 'Advanced'), ('Node.js', 'Advanced'), ('SQL', 'Intermediate'), ('Communication', 'Advanced')],
            'projects': [
                ('Placement Portal Web App', 'Built responsive career placement and application tracking dashboard', 'React, Node.js, Express, MySQL', 'Full Stack Developer', 4)
            ],
            'internships': [
                ('Microsoft', 'Frontend Development Intern', 2, 'Optimized Azure portal component rendering latency by 35%')
            ],
            'certs': [
                ('Meta Front-End Developer Certificate', 'Coursera / Meta', date(2025, 6, 10))
            ]
        },
        {
            'name': 'Rohan Verma',
            'email': 'rohan.verma@college.edu',
            'branch': 'Artificial Intelligence & Data Science',
            'semester': 6,
            'phone': '+91 9722334455',
            'cgpa': 8.4,
            'backlogs': 0,
            'aptitude': 84.0,
            'attendance': 88.0,
            'ssc': 88.0,
            'hsc': 86.0,
            'skills': [('Python', 'Advanced'), ('Machine Learning', 'Advanced'), ('Deep Learning', 'Intermediate'), ('SQL', 'Advanced'), ('Data Structures', 'Intermediate')],
            'projects': [
                ('Crop Disease Detection via Vision Transformer', 'Deep learning pipeline for agricultural disease identification', 'Python, PyTorch, OpenCV', 'ML Engineer', 5)
            ],
            'internships': [],
            'certs': [
                ('TensorFlow Developer Certificate', 'Google', date(2025, 2, 20))
            ]
        },
        {
            'name': 'Sneha Nair',
            'email': 'sneha.nair@college.edu',
            'branch': 'Electronics and Communication',
            'semester': 7,
            'phone': '+91 9633445566',
            'cgpa': 7.9,
            'backlogs': 0,
            'aptitude': 78.0,
            'attendance': 82.0,
            'ssc': 85.0,
            'hsc': 83.0,
            'skills': [('C++', 'Advanced'), ('C', 'Advanced'), ('Linux', 'Intermediate'), ('Python', 'Intermediate'), ('Data Structures', 'Intermediate')],
            'projects': [
                ('Smart IoT Home Automation Controller', 'Embedded firmware with MQTT telemetry transmission', 'C++, FreeRTOS, ESP32', 'Embedded Systems Lead', 3)
            ],
            'internships': [
                ('Texas Instruments', 'Hardware Applications Intern', 2, 'Tested high-frequency ADC evaluation boards')
            ],
            'certs': []
        },
        {
            'name': 'Vikram Singh',
            'email': 'vikram.singh@college.edu',
            'branch': 'Computer Science',
            'semester': 8,
            'phone': '+91 9544556677',
            'cgpa': 7.4,
            'backlogs': 0,
            'aptitude': 72.0,
            'attendance': 78.0,
            'ssc': 80.0,
            'hsc': 78.0,
            'skills': [('Java', 'Intermediate'), ('SQL', 'Advanced'), ('Flask', 'Intermediate'), ('Git', 'Intermediate'), ('Team Collaboration', 'Intermediate')],
            'projects': [
                ('Hospital Management System', 'CRUD database portal for patient and doctor scheduling', 'Java, Spring Boot, MySQL', 'Backend Developer', 2)
            ],
            'internships': [],
            'certs': []
        },
        {
            'name': 'Pooja Iyer',
            'email': 'pooja.iyer@college.edu',
            'branch': 'Information Technology',
            'semester': 6,
            'phone': '+91 9455667788',
            'cgpa': 8.1,
            'backlogs': 0,
            'aptitude': 82.0,
            'attendance': 84.0,
            'ssc': 89.0,
            'hsc': 87.0,
            'skills': [('Python', 'Advanced'), ('SQL', 'Advanced'), ('PowerBI', 'Advanced'), ('Communication', 'Advanced'), ('Problem Solving', 'Intermediate')],
            'projects': [
                ('Retail Sales Analytics & Customer Segmentation', 'Interactive dashboard analyzing RFM metrics and churn risk', 'Python, Pandas, PowerBI', 'Data Analyst', 3)
            ],
            'internships': [
                ('Deloitte', 'Summer Analytics Trainee', 2, 'Built business intelligence dashboards for retail clients')
            ],
            'certs': [
                ('Microsoft Certified: Azure Data Fundamentals', 'Microsoft', date(2025, 3, 12))
            ]
        },
        {
            'name': 'Aditya Kulkarni',
            'email': 'aditya.kulkarni@college.edu',
            'branch': 'Mechanical Engineering',
            'semester': 7,
            'phone': '+91 9366778899',
            'cgpa': 6.8,
            'backlogs': 1,
            'aptitude': 64.0,
            'attendance': 72.0,
            'ssc': 75.0,
            'hsc': 72.0,
            'skills': [('Python', 'Intermediate'), ('SQL', 'Intermediate'), ('Problem Solving', 'Beginner')],
            'projects': [
                ('Automated Gearbox Design Analysis', 'Finite element analysis and stress simulation', 'ANSYS, SolidWorks, Python', 'Design Lead', 3)
            ],
            'internships': [],
            'certs': []
        },
        {
            'name': 'Kavya Menon',
            'email': 'kavya.menon@college.edu',
            'branch': 'Electrical Engineering',
            'semester': 7,
            'phone': '+91 9277889900',
            'cgpa': 7.6,
            'backlogs': 0,
            'aptitude': 74.0,
            'attendance': 80.0,
            'ssc': 82.0,
            'hsc': 80.0,
            'skills': [('Python', 'Intermediate'), ('Java', 'Intermediate'), ('SQL', 'Intermediate'), ('Linux', 'Beginner')],
            'projects': [
                ('Solar Microgrid Inverter Optimization', 'Power electronics simulation with MPPT algorithms', 'MATLAB, Simulink, Python', 'Student Researcher', 4)
            ],
            'internships': [
                ('Tata Power', 'Graduate Engineering Trainee Intern', 1, 'Assisted grid reliability inspection team')
            ],
            'certs': []
        },
        {
            'name': 'Manish Gupta',
            'email': 'manish.gupta@college.edu',
            'branch': 'Computer Science',
            'semester': 8,
            'phone': '+91 9188990011',
            'cgpa': 6.2,
            'backlogs': 2,
            'aptitude': 58.0,
            'attendance': 68.0,
            'ssc': 70.0,
            'hsc': 68.0,
            'skills': [('Java', 'Beginner'), ('SQL', 'Beginner')],
            'projects': [],
            'internships': [],
            'certs': []
        },
        {
            'name': 'Divya Reddy',
            'email': 'divya.reddy@college.edu',
            'branch': 'Computer Science',
            'semester': 7,
            'phone': '+91 9099001122',
            'cgpa': 9.5,
            'backlogs': 0,
            'aptitude': 96.0,
            'attendance': 94.0,
            'ssc': 98.0,
            'hsc': 96.0,
            'skills': [('C++', 'Expert'), ('Python', 'Advanced'), ('Data Structures', 'Expert'), ('Algorithms', 'Expert'), ('System Design', 'Intermediate'), ('Docker', 'Intermediate'), ('Linux', 'Advanced'), ('Communication', 'Advanced')],
            'projects': [
                ('High-Throughput In-Memory Key-Value Store', 'C++ storage engine with custom Raft consensus implementation', 'C++, POSIX Threads, gRPC', 'Core Systems Architect', 6),
                ('Compiler for Custom Language', 'Lexer, parser, and LLVM IR generation for domain specific DSL', 'C++, LLVM, Flex/Bison', 'Author', 4)
            ],
            'internships': [
                ('Google', 'Software Engineering Intern', 3, 'Contributed patch to Borg container scheduler telemetry')
            ],
            'certs': [
                ('CodeChef 5-Star Competitive Programmer', 'CodeChef', date(2025, 1, 15))
            ]
        },
        {
            'name': 'Rahul Deshmukh',
            'email': 'rahul.deshmukh@college.edu',
            'branch': 'Civil Engineering',
            'semester': 6,
            'phone': '+91 9011223344',
            'cgpa': 6.5,
            'backlogs': 0,
            'aptitude': 66.0,
            'attendance': 76.0,
            'ssc': 74.0,
            'hsc': 72.0,
            'skills': [('SQL', 'Intermediate'), ('Python', 'Beginner'), ('Communication', 'Intermediate')],
            'projects': [
                ('Structural Integrity Testing of Recycled Concrete', 'Laboratory compressive strength testing', 'AutoCAD, Python Data Analysis', 'Team Member', 2)
            ],
            'internships': [],
            'certs': []
        },
        {
            'name': 'Meera Joshi',
            'email': 'meera.joshi@college.edu',
            'branch': 'Information Technology',
            'semester': 7,
            'phone': '+91 9022334455',
            'cgpa': 8.8,
            'backlogs': 0,
            'aptitude': 89.0,
            'attendance': 90.0,
            'ssc': 92.0,
            'hsc': 90.0,
            'skills': [('Python', 'Advanced'), ('Java', 'Advanced'), ('Data Structures', 'Advanced'), ('Algorithms', 'Intermediate'), ('SQL', 'Advanced'), ('Docker', 'Intermediate'), ('Git', 'Advanced')],
            'projects': [
                ('Microservices E-Commerce Backend', 'Decoupled order, inventory, and payment microservices with RabbitMQ', 'Java, Spring Boot, RabbitMQ, Docker, PostgreSQL', 'Backend Architect', 4)
            ],
            'internships': [
                ('Goldman Sachs', 'Summer Analyst', 2, 'Built high-throughput settlement reconciliation service')
            ],
            'certs': [
                ('Oracle Certified Professional: Java SE Developer', 'Oracle', date(2025, 5, 20))
            ]
        }
    ]

    for s_info in students_data:
        # Create User
        u = User(
            email=s_info['email'],
            role='student',
            is_active=True
        )
        u.set_password('Student@123')
        db.session.add(u)
        db.session.flush()

        # Create Profile
        prof = StudentProfile(
            user_id=u.id,
            full_name=s_info['name'],
            branch=s_info['branch'],
            semester=s_info['semester'],
            phone=s_info['phone'],
            address='College Campus Residence, Sector 4, New Delhi'
        )
        db.session.add(prof)

        # Create Academic Record
        acad = AcademicRecord(
            user_id=u.id,
            cgpa=s_info['cgpa'],
            backlogs=s_info['backlogs'],
            aptitude_score=s_info['aptitude'],
            attendance=s_info['attendance'],
            ssc_marks=s_info['ssc'],
            hsc_marks=s_info['hsc'],
            extracurricular=True if s_info['cgpa'] > 7.5 else False,
            placement_training=True
        )
        db.session.add(acad)

        # Add Skills
        for sk_name, prof_level in s_info['skills']:
            if sk_name in skill_objs:
                st_skill = StudentSkill(
                    user_id=u.id,
                    skill_id=skill_objs[sk_name].id,
                    proficiency_level=prof_level
                )
                db.session.add(st_skill)

        # Add Projects
        for title, desc, stack, role, dur in s_info['projects']:
            proj = Project(
                user_id=u.id,
                title=title,
                description=desc,
                tech_stack=stack,
                role=role,
                duration_months=dur,
                github_url='https://github.com/example/' + title.lower().replace(' ', '-')
            )
            db.session.add(proj)

        # Add Internships
        for comp_name, role, dur, desc in s_info['internships']:
            intern = Internship(
                user_id=u.id,
                company_name=comp_name,
                role=role,
                duration_months=dur,
                description=desc
            )
            db.session.add(intern)

        # Add Certifications
        for cert_name, org, dt in s_info['certs']:
            cert = Certification(
                user_id=u.id,
                name=cert_name,
                issuing_organization=org,
                issue_date=dt,
                credential_url='https://verify.certificate.org/' + org.lower().replace(' ', '')
            )
            db.session.add(cert)

        # Generate realistic Prediction History
        # Higher CGPA + Internships + Skills -> High score
        base_score = (s_info['cgpa'] * 8.5) + (s_info['aptitude'] * 0.2) + (len(s_info['skills']) * 1.5) - (s_info['backlogs'] * 22)
        score = min(max(round(base_score, 1), 12.0), 98.5)
        
        if score >= 85: r_level = 'Excellent'
        elif score >= 70: r_level = 'High'
        elif score >= 50: r_level = 'Moderate'
        else: r_level = 'Low'

        role_target = 'Software Development Engineer (SDE)'
        if 'Data' in s_info['branch'] or 'Machine Learning' in [s[0] for s in s_info['skills']]:
            role_target = 'Data Scientist / AI Engineer'
        elif 'PowerBI' in [s[0] for s in s_info['skills']]:
            role_target = 'Technology Consulting Analyst'
        elif 'React' in [s[0] for s in s_info['skills']]:
            role_target = 'Full Stack Web Developer'

        pred = Prediction(
            user_id=u.id,
            probability=score,
            readiness_level=r_level,
            recommended_role=role_target,
            features_json=json.dumps({'CGPA': s_info['cgpa'], 'Aptitude': s_info['aptitude']}),
            strengths_json=json.dumps([
                f"Strong CGPA of {s_info['cgpa']}",
                f"Completed {len(s_info['projects'])} practical technical project(s)",
                f"Aptitude score of {s_info['aptitude']}/100"
            ]),
            improvements_json=json.dumps([
                "Maintain continuous algorithm solving practice",
                "Review system design principles"
            ]),
            created_at=datetime.utcnow() - timedelta(days=5)
        )
        db.session.add(pred)

        # Add Notification
        notif = Notification(
            user_id=u.id,
            title="Campus Placement Drive Registration Open",
            message="Recruitment drives for Google, Microsoft, TCS, and Deloitte are active. Check your company eligibility.",
            type="info",
            link="/student/companies"
        )
        db.session.add(notif)

    db.session.commit()
    print(f"Seeded {len(students_data)} comprehensive student profiles with academic history, skills, and predictions.")

    # 6. Seed Sample Contact Messages
    sample_msgs = [
        ('Aarav Sharma', 'aarav.sharma@college.edu', 'Query regarding Google Drive eligibility', 'Is the Google India campus drive open for 7th semester students?'),
        ('Ananya Patel', 'ananya.patel@college.edu', 'Resume upload verification', 'I updated my PDF resume. Kindly confirm if verified by placement cell.')
    ]
    for n, e, s, m in sample_msgs:
        c_msg = ContactMessage(name=n, email=e, subject=s, message=m, is_read=False)
        db.session.add(c_msg)

    db.session.commit()
    print("Database seeding completed successfully!")


if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        seed_all()

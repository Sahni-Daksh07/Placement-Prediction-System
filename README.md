# Placement Prediction System

A full-stack, production-grade campus placement prediction web application built with **Flask**, **SQLAlchemy**, **scikit-learn**, **Bootstrap 5**, and **Chart.js**.

The system uses a soft-voting ensemble machine learning model (Logistic Regression + Random Forest + Gradient Boosting) trained on 10,000 synthetic placement records to predict student placement likelihood, identify skill gaps, evaluate company eligibility, and generate actionable career recommendations.

---

## Features

### Student Portal
- **Dashboard** — Real-time placement probability gauge, readiness tier, eligible companies count, and skill statistics
- **Profile Management** — Full demographic and academic profile with branch, semester, and contact details
- **Academic Records** — CGPA, SSC/HSC marks, aptitude score, attendance, backlogs, extracurriculars
- **Skills Inventory** — Add/remove technical and soft skills with proficiency levels
- **Resume Upload** — Secure PDF-only upload with MIME byte validation (5 MB limit)
- **ML Prediction** — On-demand placement probability prediction with readiness level, strengths, and improvement areas
- **Company Eligibility Checker** — Live eligibility evaluation against all active recruiters with root-cause diagnostics
- **Skill Gap Analysis** — Missing competency identification with priority levels and curated course recommendations
- **Personalized Recommendations** — Multi-factor company ranking with explainable "Why Recommended" rationale
- **Reports** — Downloadable CSV exports and printable prediction assessment reports

### Administrator Portal
- **Analytics Dashboard** — Campus-wide KPIs, branch distribution, readiness breakdown, Chart.js visualizations
- **Student Management** — Searchable roster with filters, pagination, activate/deactivate/delete controls
- **Student Detail View** — Complete candidate profile, academic metrics, skills, projects, internships, predictions, eligibility matrix
- **Company Management** — Add/edit companies, eligibility cut-offs, required skills, branch restrictions
- **Reports & Exports** — System-wide CSV exports (students, companies, predictions) and printable executive summary
- **Contact Messages Inbox** — Public contact form inquiries with read/delete management
- **Audit Trail** — Immutable compliance log of all administrative actions with filtering

### Security
- Session-based authentication with bcrypt password hashing
- Role-based access control (RBAC) decorators: `@student_required`, `@admin_required`
- CSRF protection on all forms via Flask-WTF
- Secure PDF upload with magic-byte validation
- Student data isolation (users can only access their own data)

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10+, Flask 3.x |
| Database | SQLite (default) / MySQL 8.0 (production) |
| ORM | SQLAlchemy + Flask-Migrate (Alembic) |
| ML Pipeline | scikit-learn (VotingClassifier ensemble) |
| Frontend | Jinja2 templates, Bootstrap 5.3, Chart.js 4 |
| Auth | Flask-Bcrypt, Flask-WTF (CSRF), Flask sessions |
| Forms | WTForms with server-side validation |
| Icons | Font Awesome 6 |

---

## Quick Start

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)
- (Optional) MySQL 8.0 for production database

### Installation

```bash
# 1. Navigate to project directory
cd placement-prediction-system

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment (copy and edit .env)
copy .env.example .env

# 4. Initialize database and seed sample data
python seed.py

# 5. Start the development server
python app.py
```

The application will be available at **http://127.0.0.1:5000**

### Default Credentials

| Role | Email | Password |
|------|-------|----------|
| Administrator | `admin@placement.local` | `Admin@123` |
| Student (any) | `aarav.sharma@college.edu` | `Student@123` |

All 12 seeded student accounts share the password `Student@123`.

---

## Project Structure

```
placement-prediction-system/
├── app.py                          # Flask application factory & CLI commands
├── config.py                       # Multi-environment configuration
├── seed.py                         # Database seeder (Admin, 12 Students, 10 Companies)
├── train.py                        # Quick model training entry point
├── requirements.txt                # Python dependencies
├── pytest.ini                      # Test configuration
├── .env / .env.example             # Environment variables
│
├── backend/
│   ├── models/                     # SQLAlchemy ORM models
│   │   ├── __init__.py             # Extensions init (db, bcrypt, migrate)
│   │   ├── user.py                 # User, StudentProfile, Resume, Notification
│   │   ├── academic.py             # AcademicRecord, Skill, StudentSkill, Cert, Project, Internship
│   │   ├── company.py              # Company, EligibilityCriteria, RequiredSkill
│   │   └── prediction.py           # Prediction, ContactMessage, AuditLog
│   │
│   ├── services/                   # Business logic layer
│   │   ├── auth_service.py         # Login, logout, session management, RBAC decorators
│   │   ├── prediction_service.py   # ML inference, feature preprocessing, readiness tiers
│   │   ├── eligibility_service.py  # Company criteria evaluation with root-cause diagnostics
│   │   ├── skill_gap_service.py    # Missing skills analysis, priority ranking, course recs
│   │   ├── recommendation_service.py # Multi-factor company ranking engine
│   │   ├── upload_service.py       # Secure PDF upload with MIME validation
│   │   └── audit_service.py        # Administrative audit logging
│   │
│   ├── forms/
│   │   └── __init__.py             # WTForms form classes
│   │
│   └── routes/
│       ├── __init__.py             # Blueprint registry
│       ├── auth_routes.py          # /login, /register, /logout
│       ├── public_routes.py        # /, /about, /contact
│       ├── student_routes.py       # /student/* (dashboard, profile, predict, etc.)
│       ├── admin_routes.py         # /admin/* (dashboard, students, companies, etc.)
│       └── report_routes.py        # /reports/* (CSV exports, printable reports)
│
├── frontend/
│   ├── static/
│   │   ├── css/style.css           # Custom design system
│   │   └── js/
│   │       ├── main.js             # Notifications, flash alerts, form validation
│   │       └── charts.js           # Chart.js dashboard visualizations
│   │
│   └── templates/
│       ├── base.html               # Root layout with navbar, footer
│       ├── layouts/                 # student_layout.html, admin_layout.html
│       ├── public/                  # index, about, contact
│       ├── auth/                    # login, register
│       ├── student/                 # dashboard, profile, academics, skills, predict, etc.
│       ├── admin/                   # dashboard, students, companies, reports, audit_log, etc.
│       ├── reports/                 # print_prediction, print_summary
│       └── errors/                 # 403, 404, 500
│
├── ml_training/
│   ├── dataset.csv                 # 10,000-row synthetic training dataset
│   ├── train_model.py              # Model training pipeline
│   ├── placement_model.joblib      # Trained ensemble model artifact
│   └── model_metadata.json         # Model metrics and metadata
│
├── tests/
│   ├── conftest.py                 # Fixtures, test client, seed data
│   ├── test_auth.py                # Auth & RBAC tests
│   ├── test_student.py             # Profile, academics, skills, resume tests
│   ├── test_prediction.py          # ML prediction tests
│   ├── test_eligibility.py         # Eligibility, skill gaps, recommendations
│   └── test_integration.py         # Full lifecycle end-to-end test
│
└── uploads/resumes/                # Secure PDF resume storage
```

---

## ML Model Details

| Metric | Value |
|--------|-------|
| Algorithm | Soft Voting Ensemble (LogisticRegressionCV + RandomForest + GradientBoosting) |
| Training Data | 10,000 synthetic records with realistic correlations |
| Accuracy | 98.52% |
| ROC-AUC | 99.62% |
| Features | CGPA, Internships, Projects, Certifications, Aptitude, Soft Skills, Extracurriculars, Placement Training, SSC/HSC, Backlogs, Attendance, Technical Skills Count |

### Readiness Tiers
- **Excellent** (≥ 85%) — Placement-ready, target top-tier companies
- **High** (70–84%) — Strong profile, minor improvements needed
- **Moderate** (50–69%) — Average readiness, focused upskilling recommended
- **Low** (< 50%) — Needs significant improvement in academic and skill areas

---

## Running Tests

```bash
python -m pytest -v tests/
```

---

## CLI Commands

```bash
# Initialize database tables
python app.py init-db

# Seed database with sample data
python app.py seed

# Retrain ML model
python app.py train-model

# Run development server
python app.py
```

---

## Database Configuration

### SQLite (Default — Zero Configuration)
The application uses SQLite by default. No database setup required.

### MySQL (Production)
Edit `.env` to configure MySQL:

```env
DB_TYPE=mysql
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=placement_db
```

Create the MySQL database first:
```sql
CREATE DATABASE placement_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

---

## License

This project is built for educational and demonstration purposes.

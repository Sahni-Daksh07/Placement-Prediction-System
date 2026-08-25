import os
import json
import numpy as np
import pandas as pd
import joblib
from flask import current_app
from backend.models import db, Prediction, Notification
from ml_training.train_model import train_and_export_model


def load_ml_model_and_metadata():
    """
    Loads serialized model and metadata. If missing, automatically trains and exports it.
    """
    model_path = current_app.config.get('ML_MODEL_PATH')
    metadata_path = current_app.config.get('ML_METADATA_PATH')
    dataset_path = os.path.join(os.path.dirname(model_path), 'dataset.csv')

    if not os.path.exists(model_path) or not os.path.exists(metadata_path):
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        pipeline, metadata = train_and_export_model(dataset_path, model_path, metadata_path)
        return pipeline, metadata

    pipeline = joblib.load(model_path)
    with open(metadata_path, 'r') as f:
        metadata = json.load(f)

    return pipeline, metadata


def get_latest_prediction(user_id):
    """Retrieves the most recent prediction record for a student."""
    return Prediction.query.filter_by(user_id=user_id).order_by(Prediction.created_at.desc()).first()


def determine_readiness_level(probability, metadata):
    """Categorizes probability into Low, Moderate, High, or Excellent."""
    thresholds = metadata.get('readiness_thresholds', {
        'Low': {'min': 0, 'max': 49.99},
        'Moderate': {'min': 50, 'max': 69.99},
        'High': {'min': 70, 'max': 84.99},
        'Excellent': {'min': 85, 'max': 100}
    })

    for level, bounds in thresholds.items():
        if bounds['min'] <= probability <= bounds['max']:
            return level
    
    if probability >= 85: return 'Excellent'
    if probability >= 70: return 'High'
    if probability >= 50: return 'Moderate'
    return 'Low'


def recommend_job_role(user, metadata):
    """
    Determines the best-fit job role based on student's technical skills and branch.
    """
    job_roles = metadata.get('job_roles_mapping', {
        'Software Development Engineer (SDE)': ['Python', 'Java', 'C++', 'Data Structures', 'Algorithms', 'SQL'],
        'Full Stack Web Developer': ['JavaScript', 'React', 'Node.js', 'HTML/CSS', 'Express', 'MongoDB'],
        'Data Scientist / AI Engineer': ['Python', 'Machine Learning', 'Data Analysis', 'Pandas', 'SQL'],
        'Cloud & DevOps Engineer': ['Linux', 'Docker', 'AWS', 'Kubernetes', 'CI/CD'],
        'Data Analyst': ['SQL', 'Excel', 'PowerBI', 'Tableau', 'Python'],
        'Quality Assurance (QA) Automation Engineer': ['Selenium', 'Java', 'Python', 'Test Automation'],
        'Cybersecurity Analyst': ['Network Security', 'Linux', 'Cryptography', 'Ethical Hacking']
    })

    student_skills = [s.skill.name.lower() for s in user.skills]
    branch = (user.profile.branch or '').lower()

    role_scores = {}
    for role, required_skills in job_roles.items():
        score = 0
        for req in required_skills:
            if req.lower() in student_skills:
                score += 2
        # Branch bonuses
        if 'computer' in branch or 'information' in branch or 'cse' in branch or 'it' in branch:
            if role in ['Software Development Engineer (SDE)', 'Full Stack Web Developer']:
                score += 1.5
        elif 'electronics' in branch or 'ece' in branch:
            if role in ['Systems & Embedded Engineer', 'Software Development Engineer (SDE)']:
                score += 1.5
        role_scores[role] = score

    # Select highest scoring role
    if role_scores and max(role_scores.values()) > 0:
        recommended = max(role_scores, key=role_scores.get)
    else:
        recommended = 'Software Development Engineer (SDE)'

    return recommended


def extract_strengths_and_improvements(features, feature_means):
    """
    Computes explainable strengths and actionable improvement areas based on student features vs norms.
    """
    strengths = []
    improvements = []

    # CGPA evaluation
    cgpa = features['CGPA']
    if cgpa >= 8.5:
        strengths.append(f"Outstanding academic CGPA ({cgpa:.2f}), placing you in the top tier of candidates.")
    elif cgpa >= 7.5:
        strengths.append(f"Strong academic performance with CGPA of {cgpa:.2f}.")
    elif cgpa < 6.5:
        improvements.append(f"Current CGPA ({cgpa:.2f}) is below preferred criteria for tier-1 IT firms (typically >= 7.0).")

    # Backlogs
    backlogs = features['Backlogs']
    if backlogs == 0:
        strengths.append("Clean academic record with zero active backlogs.")
    else:
        improvements.append(f"You have {backlogs} active backlog(s). Clearing all backlogs will significantly boost your eligibility.")

    # Aptitude Score
    aptitude = features['AptitudeTestScore']
    if aptitude >= 80:
        strengths.append(f"Excellent aptitude test score ({aptitude:.1f}/100), key for clearing initial screening rounds.")
    elif aptitude < 60:
        improvements.append(f"Aptitude test score ({aptitude:.1f}/100) is low. Practice quantitative, logical, and verbal reasoning.")

    # Internships
    internships = features['Internships']
    if internships >= 1:
        strengths.append(f"Practical industry experience with {internships} verified internship(s).")
    else:
        improvements.append("No internships listed. Completing at least 1 summer or winter internship will greatly enhance your profile.")

    # Projects
    projects = features['Projects']
    if projects >= 2:
        strengths.append(f"Robust project portfolio with {projects} technical projects.")
    elif projects == 0:
        improvements.append("No technical projects added. Build and showcase at least 2 full-stack or domain-specific projects.")

    # Technical Skills
    tech_count = features['TechnicalSkillsCount']
    if tech_count >= 5:
        strengths.append(f"Diverse technical skill stack with {tech_count} validated skills.")
    elif tech_count < 3:
        improvements.append(f"Limited skills catalog ({tech_count} skills). Add in-demand programming languages, frameworks, and databases.")

    # Certifications
    certs = features['Workshops_Certifications']
    if certs >= 2:
        strengths.append(f"Demonstrated continuous learning with {certs} industry certifications.")
    elif certs == 0:
        improvements.append("Consider earning recognized certifications (e.g. AWS, Oracle Java, Meta Frontend, Google Cloud).")

    # Attendance
    attendance = features['Attendance']
    if attendance >= 85:
        strengths.append(f"High campus attendance rate ({attendance:.1f}%).")
    elif attendance < 75:
        improvements.append(f"Attendance ({attendance:.1f}%) is below 75%. Maintain regular attendance to avoid placement policy disqualification.")

    # Ensure at least 2-3 items in each list
    if not strengths:
        strengths.append("Foundational coursework completed in engineering curriculum.")
        strengths.append("Active registration in college placement readiness program.")
    if not improvements:
        improvements.append("Maintain consistent problem solving practice on LeetCode/HackerRank.")
        improvements.append("Conduct mock technical and HR interviews with peers or mentors.")

    return strengths[:4], improvements[:4]


def generate_student_prediction(user):
    """
    Gathers student profile data, performs ML inference, determines readiness and recommended role,
    persists results to MySQL/SQLite database, and generates in-app notifications.
    """
    if not user.profile or not user.academic_record:
        raise ValueError("Incomplete student profile. Please complete your academic details before running placement prediction.")

    pipeline, metadata = load_ml_model_and_metadata()

    # Aggregate student metrics
    academic = user.academic_record
    internships_count = user.internships.count()
    projects_count = user.projects.count()
    certs_count = user.certifications.count()
    
    # Skills aggregation
    all_skills = user.skills.all()
    tech_skills_count = sum(1 for s in all_skills if s.skill.category in ['programming', 'technical', 'tool'])
    soft_skills_count = sum(1 for s in all_skills if s.skill.category == 'soft')
    soft_rating = min(round(2.5 + (soft_skills_count * 0.6), 1), 5.0)

    # Assemble feature dictionary matching exact training column order
    features = {
        'CGPA': float(academic.cgpa or 0.0),
        'Internships': int(internships_count),
        'Projects': int(projects_count),
        'Workshops_Certifications': int(certs_count),
        'AptitudeTestScore': float(academic.aptitude_score or 50.0),
        'SoftSkillsRating': float(soft_rating),
        'ExtracurricularActivities': 1 if academic.extracurricular else 0,
        'PlacementTraining': 1 if academic.placement_training else 1,
        'SSC_Marks': float(academic.ssc_marks or (academic.cgpa * 9.5 if academic.cgpa else 65.0)),
        'HSC_Marks': float(academic.hsc_marks or (academic.cgpa * 9.2 if academic.cgpa else 65.0)),
        'Backlogs': int(academic.backlogs or 0),
        'Attendance': float(academic.attendance or 75.0),
        'TechnicalSkillsCount': int(tech_skills_count)
    }

    feature_cols = metadata.get('features', list(features.keys()))
    df_input = pd.DataFrame([[features[c] for c in feature_cols]], columns=feature_cols)

    # ML Inference
    prob_array = pipeline.predict_proba(df_input)
    raw_probability = float(prob_array[0][1]) * 100.0
    probability = round(np.clip(raw_probability, 5.0, 99.0), 1)

    readiness_level = determine_readiness_level(probability, metadata)
    recommended_role = recommend_job_role(user, metadata)
    
    strengths, improvements = extract_strengths_and_improvements(
        features, metadata.get('feature_means', {})
    )

    # Save to database
    prediction = Prediction(
        user_id=user.id,
        probability=probability,
        readiness_level=readiness_level,
        recommended_role=recommended_role,
        features_json=json.dumps(features),
        strengths_json=json.dumps(strengths),
        improvements_json=json.dumps(improvements)
    )
    db.session.add(prediction)

    # Add in-app notification
    notif = Notification(
        user_id=user.id,
        title="Placement Prediction Generated",
        message=f"Your latest placement readiness score is {probability:.1f}% ({readiness_level} Readiness). Recommended Role: {recommended_role}.",
        type="primary" if probability >= 70 else "warning",
        link="/student/predict"
    )
    db.session.add(notif)
    db.session.commit()

    return prediction

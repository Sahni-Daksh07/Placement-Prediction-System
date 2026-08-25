"""
Placement Prediction Model Trainer
Builds, evaluates, and exports a scikit-learn ML pipeline for campus placement probability estimation.
"""

import os
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegressionCV
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report
)

def generate_placement_dataset(filepath, n_samples=10000, random_state=42):
    """
    Generates a realistic placement dataset with 10,000 records
    capturing real campus placement correlation structures.
    """
    np.random.seed(random_state)
    
    # 1. CGPA: Beta distribution scaled to 5.0 - 9.9
    cgpa_raw = np.random.beta(5, 2, n_samples)
    cgpa = np.round(5.0 + cgpa_raw * 4.8, 2)
    cgpa = np.clip(cgpa, 5.0, 10.0)

    # 2. SSC & HSC Marks (10th & 12th %)
    ssc_marks = np.round(np.clip(cgpa * 8.5 + np.random.normal(12, 6, n_samples), 50, 99), 1)
    hsc_marks = np.round(np.clip(cgpa * 8.2 + np.random.normal(14, 7, n_samples), 50, 99), 1)

    # 3. Aptitude Test Score (0 - 100)
    aptitude = np.round(np.clip(cgpa * 8.0 + np.random.normal(15, 8, n_samples), 35, 100), 1)

    # 4. Attendance Percentage (50 - 100)
    attendance = np.round(np.clip(70 + (cgpa - 6) * 6 + np.random.normal(0, 7, n_samples), 50, 100), 1)

    # 5. Active Backlogs (0 to 4) - inversely related to CGPA
    backlog_prob = np.clip(1.0 - (cgpa - 5.0) / 4.0, 0.05, 0.9)
    backlogs = np.array([np.random.choice([0, 1, 2, 3, 4], p=[0.75, 0.15, 0.06, 0.03, 0.01]) if bp < 0.3 else 
                         np.random.choice([0, 1, 2, 3, 4], p=[0.35, 0.30, 0.20, 0.10, 0.05]) for bp in backlog_prob])

    # 6. Internships (0 to 4)
    internships = np.random.choice([0, 1, 2, 3, 4], size=n_samples, p=[0.35, 0.38, 0.18, 0.07, 0.02])

    # 7. Projects (0 to 6)
    projects = np.random.choice([0, 1, 2, 3, 4, 5, 6], size=n_samples, p=[0.08, 0.22, 0.35, 0.22, 0.09, 0.03, 0.01])

    # 8. Workshops / Certifications (0 to 5)
    certifications = np.random.choice([0, 1, 2, 3, 4, 5], size=n_samples, p=[0.15, 0.30, 0.30, 0.15, 0.07, 0.03])

    # 9. Technical Skills Count (1 to 12)
    tech_skills_count = np.random.choice(range(1, 13), size=n_samples, p=[0.05, 0.08, 0.12, 0.18, 0.20, 0.15, 0.10, 0.05, 0.03, 0.02, 0.01, 0.01])

    # 10. Soft Skills Rating (1.0 to 5.0)
    soft_skills = np.round(np.clip(2.5 + np.random.normal(1.0, 0.7, n_samples), 1.0, 5.0), 1)

    # 11. Extracurricular Activities (0 or 1)
    extracurricular = np.random.choice([0, 1], size=n_samples, p=[0.45, 0.55])

    # 12. Placement Training Attended (0 or 1)
    placement_training = np.random.choice([0, 1], size=n_samples, p=[0.30, 0.70])

    # Calculate realistic Placement Probability Logit
    # Weights reflecting industry placement evaluation criteria
    z = (
        0.55 * (cgpa - 7.0) +
        0.035 * (aptitude - 65) +
        0.015 * (attendance - 75) +
        0.38 * internships +
        0.28 * (projects - 1.5) +
        0.22 * (certifications - 1.0) +
        0.18 * (tech_skills_count - 3.0) +
        0.30 * (soft_skills - 3.0) +
        0.25 * extracurricular +
        0.35 * placement_training +
        0.012 * (ssc_marks - 65) +
        0.014 * (hsc_marks - 65) -
        0.95 * backlogs +
        np.random.normal(0, 0.45, n_samples)
    )

    prob = 1.0 / (1.0 + np.exp(-z))
    placement_status = (prob >= 0.50).astype(int)

    df = pd.DataFrame({
        'StudentID': range(1001, 1001 + n_samples),
        'CGPA': cgpa,
        'Internships': internships,
        'Projects': projects,
        'Workshops_Certifications': certifications,
        'AptitudeTestScore': aptitude,
        'SoftSkillsRating': soft_skills,
        'ExtracurricularActivities': extracurricular,
        'PlacementTraining': placement_training,
        'SSC_Marks': ssc_marks,
        'HSC_Marks': hsc_marks,
        'Backlogs': backlogs,
        'Attendance': attendance,
        'TechnicalSkillsCount': tech_skills_count,
        'PlacementProbability': np.round(prob, 4),
        'PlacementStatus': placement_status
    })

    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    df.to_csv(filepath, index=False)
    print(f"Generated placement dataset with {len(df)} records at {filepath}")
    return df


def train_and_export_model(dataset_path, model_path, metadata_path):
    """
    Trains the placement prediction model pipeline and exports serialized artifacts.
    """
    if not os.path.exists(dataset_path):
        print(f"Dataset not found at {dataset_path}. Generating dataset...")
        df = generate_placement_dataset(dataset_path)
    else:
        df = pd.read_csv(dataset_path)
        print(f"Loaded existing dataset with {len(df)} records.")

    # Features selected for model training
    feature_cols = [
        'CGPA',
        'Internships',
        'Projects',
        'Workshops_Certifications',
        'AptitudeTestScore',
        'SoftSkillsRating',
        'ExtracurricularActivities',
        'PlacementTraining',
        'SSC_Marks',
        'HSC_Marks',
        'Backlogs',
        'Attendance',
        'TechnicalSkillsCount'
    ]

    X = df[feature_cols]
    y = df['PlacementStatus']

    # Train / Test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    # Build ensemble pipeline: StandardScaler + LogisticRegressionCV + RandomForest
    scaler = StandardScaler()
    
    log_reg = LogisticRegressionCV(cv=5, max_iter=1000, random_state=42)
    rf_clf = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
    gb_clf = GradientBoostingClassifier(n_estimators=100, learning_rate=0.08, max_depth=4, random_state=42)

    # Soft Voting Ensemble for calibrated, stable, smooth probabilities
    ensemble = VotingClassifier(
        estimators=[
            ('lr', log_reg),
            ('rf', rf_clf),
            ('gb', gb_clf)
        ],
        voting='soft',
        weights=[1.0, 1.2, 1.2]
    )

    pipeline = Pipeline([
        ('scaler', scaler),
        ('classifier', ensemble)
    ])

    print("Training placement prediction ensemble model...")
    pipeline.fit(X_train, y_train)

    # Evaluate model
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_prob)

    print("\n" + "="*50)
    print("MODEL EVALUATION RESULTS")
    print("="*50)
    print(f"Accuracy : {acc * 100:.2f}%")
    print(f"Precision: {prec * 100:.2f}%")
    print(f"Recall   : {rec * 100:.2f}%")
    print(f"F1 Score : {f1 * 100:.2f}%")
    print(f"ROC-AUC  : {roc_auc * 100:.2f}%")
    print("="*50)
    print("\nClassification Report:\n", classification_report(y_test, y_pred))

    # Feature Importance analysis (using Random Forest estimator from pipeline)
    rf_fitted = pipeline.named_steps['classifier'].named_estimators_['rf']
    importances = dict(zip(feature_cols, rf_fitted.feature_importances_.round(4).tolist()))

    # Calculate baseline statistical norms for feature comparisons
    feature_means = X.mean().to_dict()
    feature_stds = X.std().to_dict()

    metadata = {
        'model_name': 'EnsemblePlacementPredictor_v1.1',
        'algorithm': 'StandardScaler + SoftVoting (LogisticRegressionCV, RandomForest, GradientBoosting)',
        'metrics': {
            'accuracy': round(acc, 4),
            'precision': round(prec, 4),
            'recall': round(rec, 4),
            'f1_score': round(f1, 4),
            'roc_auc': round(roc_auc, 4)
        },
        'features': feature_cols,
        'feature_importances': importances,
        'feature_means': feature_means,
        'feature_stds': feature_stds,
        'readiness_thresholds': {
            'Low': {'min': 0, 'max': 49.99, 'badge': 'danger', 'description': 'Needs substantial improvement across fundamentals and projects.'},
            'Moderate': {'min': 50, 'max': 69.99, 'badge': 'warning', 'description': 'On track; strengthen interview prep, DSA, and technical depth.'},
            'High': {'min': 70, 'max': 84.99, 'badge': 'info', 'description': 'Competitive profile with solid academic and project credentials.'},
            'Excellent': {'min': 85, 'max': 100, 'badge': 'success', 'description': 'Outstanding candidate ready for tier-1 product and consulting firms.'}
        },
        'job_roles_mapping': {
            'Software Development Engineer (SDE)': ['Python', 'Java', 'C++', 'Data Structures', 'Algorithms', 'SQL', 'Git'],
            'Full Stack Web Developer': ['JavaScript', 'React', 'Node.js', 'HTML/CSS', 'Express', 'MongoDB', 'REST APIs'],
            'Data Scientist / AI Engineer': ['Python', 'Machine Learning', 'Data Analysis', 'Pandas', 'SQL', 'Deep Learning', 'Statistics'],
            'Cloud & DevOps Engineer': ['Linux', 'Docker', 'AWS', 'Kubernetes', 'CI/CD', 'Python', 'Networking'],
            'Data Analyst / Business Intelligence': ['SQL', 'Excel', 'PowerBI', 'Tableau', 'Python', 'Statistics', 'Communication'],
            'Cybersecurity Analyst': ['Network Security', 'Linux', 'Cryptography', 'Ethical Hacking', 'Python', 'SOC'],
            'Quality Assurance (QA) Automation Engineer': ['Selenium', 'Java', 'Python', 'Test Automation', 'SQL', 'Jira'],
            'Systems & Embedded Engineer': ['C', 'C++', 'Microcontrollers', 'Embedded Systems', 'RTOS', 'Linux']
        }
    }

    # Save model and metadata
    os.makedirs(os.path.dirname(os.path.abspath(model_path)), exist_ok=True)
    joblib.dump(pipeline, model_path)
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=4)

    print(f"\nSaved trained model to: {model_path}")
    print(f"Saved model metadata to: {metadata_path}")
    return pipeline, metadata


if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_file = os.path.join(base_dir, 'dataset.csv')
    model_file = os.path.join(base_dir, 'placement_model.joblib')
    metadata_file = os.path.join(base_dir, 'model_metadata.json')

    train_and_export_model(dataset_file, model_file, metadata_file)

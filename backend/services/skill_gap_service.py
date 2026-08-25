from collections import defaultdict
from backend.models import Company, CompanyEligibilityCriteria, CompanyRequiredSkill, Skill
from backend.services.eligibility_service import evaluate_company_eligibility


# Curated learning pathways and course recommendations for in-demand skills
SKILL_LEARNING_RESOURCES = {
    'python': {
        'courses': ['Python for Everybody (Coursera)', 'Complete Python Developer (Udemy)'],
        'certifications': ['PCEP - Certified Entry-Level Python Programmer', 'PCAP - Python Certified Associate'],
        'duration': '4-6 weeks'
    },
    'java': {
        'courses': ['Java Programming Masterclass (Udemy)', 'Object Oriented Programming in Java (Duke/Coursera)'],
        'certifications': ['Oracle Certified Professional: Java SE Developer', 'Oracle Certified Associate Java Programmer'],
        'duration': '6-8 weeks'
    },
    'c++': {
        'courses': ['Beginning C++ Programming (Udemy)', 'C++ Nanodegree (Udacity)'],
        'certifications': ['CPA - C++ Certified Associate Programmer'],
        'duration': '6-8 weeks'
    },
    'data structures': {
        'courses': ['Algorithms Specialization (Stanford/Coursera)', 'Data Structures & Algorithms in Java/C++ (Udemy)'],
        'certifications': ['HackerRank Problem Solving (Advanced) Certificate', 'LeetCode 75 Study Badge'],
        'duration': '8-10 weeks'
    },
    'algorithms': {
        'courses': ['Algorithms, Part I & II (Princeton/Coursera)', 'Competitive Programmer Core Curriculum'],
        'certifications': ['CodeChef Certified Data Structure & Algorithm Specialist'],
        'duration': '8-10 weeks'
    },
    'react': {
        'courses': ['Meta Front-End Developer Certificate (Coursera)', 'The Complete React Developer Guide (Udemy)'],
        'certifications': ['Meta Certified Front-End Developer', 'OpenJS Node.js Application Developer'],
        'duration': '5-7 weeks'
    },
    'node.js': {
        'courses': ['NodeJS - The Complete Guide (Udemy)', 'Server-side Development with NodeJS (Coursera)'],
        'certifications': ['OpenJS Certified Node.js Application Developer (JSNAD)'],
        'duration': '4-6 weeks'
    },
    'sql': {
        'courses': ['The Complete SQL Bootcamp (Udemy)', 'Databases: Relational Databases and SQL (Stanford)'],
        'certifications': ['Oracle Database SQL Certified Associate', 'Microsoft Certified: Azure Data Fundamentals'],
        'duration': '3-4 weeks'
    },
    'docker': {
        'courses': ['Docker & Kubernetes: The Practical Guide (Udemy)', 'Containers on AWS (Coursera)'],
        'certifications': ['Docker Certified Associate (DCA)', 'Certified Kubernetes Application Developer (CKAD)'],
        'duration': '4-5 weeks'
    },
    'aws': {
        'courses': ['AWS Certified Solutions Architect Course (Stephane Maarek)', 'AWS Cloud Practitioner Essentials'],
        'certifications': ['AWS Certified Cloud Practitioner', 'AWS Certified Solutions Architect - Associate'],
        'duration': '6-8 weeks'
    },
    'machine learning': {
        'courses': ['Machine Learning Specialization (Andrew Ng / DeepLearning.AI)', 'Applied Data Science with Python (UMich)'],
        'certifications': ['TensorFlow Developer Certificate', 'AWS Certified Machine Learning - Specialty'],
        'duration': '8-12 weeks'
    },
    'communication': {
        'courses': ['Improving Communication Skills (UPenn/Coursera)', 'Business English & Workplace Communication'],
        'certifications': ['Toastmasters International Public Speaking Certificate', 'British Council EnglishScore'],
        'duration': '3-4 weeks'
    }
}


def analyze_skill_gaps(user):
    """
    Analyzes student's current skills against requirements of all active campus recruitment companies.
    Returns:
        missing_tech_skills: list of dicts with name, category, demand_count, priority, unlockable_companies, courses, certs
        missing_soft_skills: list of dicts
        acquired_skills_count: int
        total_market_skills_count: int
    """
    student_skill_ids = {s.skill_id for s in user.skills}
    student_skill_names = {s.skill.name.lower() for s in user.skills}

    # Query all active required skills across companies
    active_companies = Company.query.filter_by(is_active=True).all()
    
    skill_demand_counts = defaultdict(int)
    skill_objects = {}
    skill_to_companies = defaultdict(list)
    skill_unlock_potential = defaultdict(list)

    for comp in active_companies:
        for crit in comp.criteria.filter_by(is_active=True).all():
            eval_res = evaluate_company_eligibility(user, crit)
            missing_for_this = [m.lower() for m in eval_res['missing_skills']]
            
            # Check if this company would become eligible solely if missing skills are acquired
            other_reasons = [r for r in eval_res['reasons'] if not r.startswith("Missing mandatory required skill")]

            for req in crit.required_skills.all():
                sk = req.skill
                sk_name_lower = sk.name.lower()
                skill_objects[sk_name_lower] = sk
                skill_demand_counts[sk_name_lower] += 1
                skill_to_companies[sk_name_lower].append(f"{comp.name} ({crit.job_role})")

                if sk_name_lower not in student_skill_names:
                    # If the only barrier is skills and academic criteria is met
                    if len(other_reasons) == 0:
                        skill_unlock_potential[sk_name_lower].append(f"{comp.name} ({crit.job_role})")

    missing_tech_skills = []
    missing_soft_skills = []

    for sk_name_lower, sk_obj in skill_objects.items():
        if sk_name_lower not in student_skill_names:
            demand = skill_demand_counts[sk_name_lower]
            priority = 'High' if demand >= 3 else ('Medium' if demand == 2 else 'Low')
            
            # Retrieve resource recommendations
            resource_info = SKILL_LEARNING_RESOURCES.get(sk_name_lower, {
                'courses': [f'Foundations of {sk_obj.name} (Coursera/Udemy)', f'Advanced {sk_obj.name} Mastery'],
                'certifications': [f'Professional {sk_obj.name} Certificate'],
                'duration': '4-6 weeks'
            })

            item = {
                'skill_id': sk_obj.id,
                'name': sk_obj.name,
                'category': sk_obj.category,
                'demand_count': demand,
                'priority': priority,
                'unlockable_companies': list(set(skill_unlock_potential[sk_name_lower])),
                'all_target_companies': list(set(skill_to_companies[sk_name_lower])),
                'courses': resource_info['courses'],
                'certifications': resource_info['certifications'],
                'duration': resource_info['duration']
            }

            if sk_obj.category == 'soft':
                missing_soft_skills.append(item)
            else:
                missing_tech_skills.append(item)

    # Sort by demand count descending
    missing_tech_skills.sort(key=lambda x: (x['demand_count'], x['priority'] == 'High'), reverse=True)
    missing_soft_skills.sort(key=lambda x: x['demand_count'], reverse=True)

    return {
        'missing_tech_skills': missing_tech_skills,
        'missing_soft_skills': missing_soft_skills,
        'total_missing_count': len(missing_tech_skills) + len(missing_soft_skills),
        'acquired_skills_count': len(student_skill_names),
        'total_market_skills_count': len(skill_objects)
    }


def get_recommended_courses_and_certifications(user):
    """Returns curated overall learning paths based on student's missing high-priority skills."""
    gap_data = analyze_skill_gaps(user)
    top_missing = gap_data['missing_tech_skills'][:5]
    
    pathways = []
    for item in top_missing:
        pathways.append({
            'skill_name': item['name'],
            'priority': item['priority'],
            'unlocks': len(item['unlockable_companies']),
            'courses': item['courses'],
            'certifications': item['certifications'],
            'duration': item['duration']
        })
    return pathways

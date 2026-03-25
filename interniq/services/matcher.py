def calculate_match(user_skills_objects, required_skills_list):
    """
    Compares user skills against required skills.
    Returns: match_score (float), matching_skills (list), missing_skills (list)
    """
    if not required_skills_list:
        return 100.0, [], []
        
    user_skill_names = set(str(s.skill).lower() for s in user_skills_objects)
    
    matching_skills = []
    missing_skills = []
    
    for req_skill in required_skills_list:
        if str(req_skill).lower() in user_skill_names:
            matching_skills.append(req_skill)
        else:
            missing_skills.append(req_skill)
            
    match_score = (len(matching_skills) / len(required_skills_list)) * 100
    return round(match_score), matching_skills, missing_skills

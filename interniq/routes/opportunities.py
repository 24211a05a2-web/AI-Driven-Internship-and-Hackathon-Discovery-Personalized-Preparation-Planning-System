from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from models.opportunity import Internship, Hackathon
from models.user import UserSkill
from services.matcher import calculate_match

opportunities_bp = Blueprint('opportunities', __name__)

@opportunities_bp.route('/internships')
@login_required
def internships():
    user_skills = UserSkill.query.filter_by(user_id=current_user.id).all()
    all_internships = Internship.query.all()
    
    results = []
    for intern in all_internships:
        match_score, matching, missing = calculate_match(user_skills, intern.skills_list)
        results.append({
            'internship': intern,
            'match_score': match_score,
            'matching_skills': matching,
            'missing_skills': missing
        })
        
    # Filtering
    domain_filter = request.args.get('domain')
    if domain_filter:
        results = [r for r in results if r['internship'].domain == domain_filter]
        
    min_match = request.args.get('min_match')
    if min_match and min_match.isdigit():
        results = [r for r in results if r['match_score'] >= int(min_match)]
        
    # Sort by highest match score
    results.sort(key=lambda x: x['match_score'], reverse=True)
    
    # Get distinct domains for the filter dropdown
    domains = list(set([i.domain for i in all_internships if i.domain]))
    
    return render_template('internships.html', results=results, domains=domains, 
                           current_domain=domain_filter, current_match=min_match)

@opportunities_bp.route('/hackathons')
@login_required
def hackathons():
    user_skills = UserSkill.query.filter_by(user_id=current_user.id).all()
    all_hackathons = Hackathon.query.all()
    
    results = []
    for hack in all_hackathons:
        match_score, matching, missing = calculate_match(user_skills, hack.skills_list)
        
        # Determine badge logic
        # 50% match or 2+ overlaps loosely considered beginner friendly here
        badge = "Beginner Friendly" if match_score >= 50 else "Advanced"
            
        results.append({
            'hackathon': hack,
            'match_score': match_score,
            'matching_skills': matching,
            'missing_skills': missing,
            'badge': badge
        })
        
    results.sort(key=lambda x: x['match_score'], reverse=True)
    return render_template('hackathons.html', results=results)

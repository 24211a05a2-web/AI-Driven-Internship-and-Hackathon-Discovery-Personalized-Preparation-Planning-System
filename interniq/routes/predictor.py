import json
import anthropic
from flask import Blueprint, render_template, request, jsonify, current_app
from flask_login import login_required, current_user
from extensions import db
from models.opportunity import Internship, Hackathon
from models.user import UserSkill
from models.plan import Plan, PlanWeek
from models.progress import Progress
from services.matcher import calculate_match

predictor_bp = Blueprint('predictor', __name__)

@predictor_bp.route('/')
@login_required
def index():
    internships = Internship.query.all()
    hackathons = Hackathon.query.all()
    return render_template('predictor.html', internships=internships, hackathons=hackathons)

@predictor_bp.route('/api/predict', methods=['POST'])
@login_required
def predict():
    data = request.json
    target_type = data.get('type')
    target_id = data.get('id')
    
    if target_type == 'internship':
        target = Internship.query.get_or_404(target_id)
        req_skills = json.loads(target.required_skills)
        target_name = f"{target.title} at {target.company}"
    else:
        target = Hackathon.query.get_or_404(target_id)
        req_skills = json.loads(target.required_skills)
        target_name = target.title
        
    user_skills = UserSkill.query.filter_by(user_id=current_user.id).all()
    match_score, missing = calculate_match(user_skills, req_skills)
    
    total_hours = db.session.query(db.func.sum(Progress.hours_logged)).filter(Progress.user_id == current_user.id).scalar() or 0.0
    
    total_weeks = PlanWeek.query.join(Plan).filter(Plan.user_id == current_user.id).count()
    completed_weeks = PlanWeek.query.join(Plan).filter(Plan.user_id == current_user.id, PlanWeek.status == 'Completed').count()
    completion_pct = int((completed_weeks / total_weeks * 100)) if total_weeks > 0 else 0
    
    system_prompt = f"""You are an expert career outcomes predictor. 
You are evaluating a candidate for: {target_name}.

Candidate Info:
- Base Skill Match: {match_score}%
- Missing Skills: {', '.join(missing) if missing else 'None'}
- Total Study Hours Logged: {total_hours} hr
- Study Plan Completion: {completion_pct}%

Based on these specific metrics, provide a strict JSON response estimating their readiness. Do NOT wrap in markdown blocks if possible, just raw JSON.
Format MUST strictly match:
{{
  "readiness_score": <number 0-100>,
  "verdict": "<short phrase like 'Highly Ready', 'Getting There', or 'Needs More Prep'>",
  "top_advice": "<1 concise sentence outlining exactly what they must do next based on their missing skills or lack of hours>"
}}
"""

    client = anthropic.Anthropic(api_key=current_app.config['ANTHROPIC_API_KEY'])
    try:
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=200,
            system="You only output absolute raw JSON without markdown formatting. Never add text outside the JSON.",
            messages=[{"role": "user", "content": system_prompt}]
        )
        text = response.content[0].text.strip()
        
        # Clean markdown wrappers if sonnet is being stubborn
        if text.startswith("```json"):
            text = text.replace("```json", "", 1)
        if text.endswith("```"):
            text = text.rsplit("```", 1)[0]
            
        parsed = json.loads(text.strip())
        return jsonify(parsed)
    except Exception as e:
        print(f"Prediction Error: {e}")
        return jsonify({"error": "Failed to compute prediction.", "details": str(e)}), 500

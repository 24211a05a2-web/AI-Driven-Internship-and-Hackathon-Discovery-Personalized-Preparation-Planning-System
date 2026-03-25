import json
import anthropic
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, current_app
from flask_login import login_required, current_user
from extensions import db
from models.plan import Plan, PlanWeek
from models.progress import ExamResult, WeakArea

exam_bp = Blueprint('exam', __name__)

@exam_bp.route('/generate/<int:week_id>', methods=['GET'])
@login_required
def generate(week_id):
    week = PlanWeek.query.get_or_404(week_id)
    plan = Plan.query.get(week.plan_id)
    if plan.user_id != current_user.id:
        return {"error": "Unauthorized"}, 403

    client = anthropic.Anthropic(api_key=current_app.config['ANTHROPIC_API_KEY'])
    system_prompt = f"""Generate a crisp, difficult 5-question multiple choice technical quiz assessing knowledge of '{week.focus_skill}'. 
Return STRICT JSON ONLY. Format must exactly match this array of objects:
[
  {{
    "q": "What is...?",
    "options": ["A (Wrong)", "B (Correct)", "C (Wrong)", "D (Wrong)"],
    "answer": 1, 
    "explanation": "Because..."
  }}
]
The 'answer' MUST be the 0-indexed integer of the correct option."""

    try:
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=600,
            system="You return only raw parseable JSON.",
            messages=[{"role": "user", "content": system_prompt}]
        )
        text = response.content[0].text.strip()
        if text.startswith("```json"): text = text.replace("```json", "", 1)
        if text.endswith("```"): text = text.rsplit("```", 1)[0]
        
        quiz_data = json.loads(text.strip())
        return render_template('exam.html', quiz=quiz_data, week=week)
    except Exception as e:
        print(f"Exam Error: {e}")
        flash("Failed to generate exam from knowledge base. Please try again.", "error")
        return redirect(url_for('plan.view', plan_id=plan.id))

@exam_bp.route('/submit', methods=['POST'])
@login_required
def submit():
    data = request.json
    week_id = data.get('week_id')
    score = data.get('score', 0)
    total = data.get('total', 5)
    skill = data.get('skill', 'Unknown')
    
    # 12. Save Exam Result
    result = ExamResult(user_id=current_user.id, skill=skill, score=score, total_questions=total)
    db.session.add(result)
    
    # 11. WEAK AREA DETECTION
    if score < total:
        w_prompt = f"The user scored {score}/{total} on a {skill} exam (meaning they answered {total-score} questions incorrectly). What is a single likely conceptual weak area or foundational issue they are struggling with? Return strict JSON: {{\"concept\": \"...\", \"why_struggling\": \"...\", \"recommended_resource\": \"short description of what to google\"}}"
        client = anthropic.Anthropic(api_key=current_app.config['ANTHROPIC_API_KEY'])
        try:
            res = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=200,
                system="Return only JSON.",
                messages=[{"role": "user", "content": w_prompt}]
            )
            w_text = res.content[0].text.strip()
            if w_text.startswith("```json"): w_text = w_text.replace("```json", "", 1)
            if w_text.endswith("```"): w_text = w_text.rsplit("```", 1)[0]
            
            w_data = json.loads(w_text.strip())
            wa = WeakArea(
                user_id=current_user.id, 
                concept=w_data.get('concept', skill),
                why_struggling=w_data.get('why_struggling', 'Foundational review required.'),
                recommended_resource=w_data.get('recommended_resource', 'Review core principles.')
            )
            db.session.add(wa)
        except Exception as e:
            print("Weak area generation failed:", e)

    db.session.commit()
    return jsonify({"success": True})

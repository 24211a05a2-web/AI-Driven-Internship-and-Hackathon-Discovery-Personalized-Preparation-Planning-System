from flask import Blueprint, request, jsonify, flash, redirect, url_for, current_app
from flask_login import login_required, current_user
from extensions import db
from models.plan import Plan, PlanWeek
from models.progress import Progress, AIFeedback
import anthropic

feedback_bp = Blueprint('feedback', __name__)

@feedback_bp.route('/generate/<int:plan_id>', methods=['POST'])
@login_required
def generate(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    if plan.user_id != current_user.id:
        flash("Unauthorized", "error")
        return redirect(url_for('auth.dashboard'))
        
    weeks = PlanWeek.query.filter_by(plan_id=plan.id).all()
    progress_entries = Progress.query.filter_by(plan_id=plan.id).all()
    
    summary = f"Plan Focus: {plan.target_type.capitalize()} ID {plan.target_id}\n\n"
    for w in weeks:
        prog = next((p for p in progress_entries if p.week_number == w.week_number), None)
        status = prog.status if prog else "Not Started"
        hours = prog.hours_logged if prog else 0.0
        notes = prog.notes if prog else "No notes."
        planned_hours = (w.daily_hours_needed or 0) * 7.0
        summary += f"Week {w.week_number} (Focus: {w.focus_skill}) | Planned: {planned_hours:.1f}hrs | Actual: {hours:.1f}hrs | Status: {status} | User Notes: {notes}\n"
        
    system_prompt = f"""You are InternIQ's empathetic tech career coach. Review the student's telemetry against their learning plan:

{summary}

Write a short, highly encouraging 2-3 sentence paragraph providing specific feedback. 
Highlight precisely what they are doing well based on their logged hours/notes, and point out one area they might be falling behind on (if any). 
Be conversational, warm, and hyper-specific to the skills mentioned above."""

    client = anthropic.Anthropic(api_key=current_app.config['ANTHROPIC_API_KEY'])
    try:
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=250,
            system="Provide only the feedback text without intro/outro.",
            messages=[{"role": "user", "content": system_prompt}]
        )
        feedback_text = response.content[0].text.strip()
        
        fb = AIFeedback(user_id=current_user.id, plan_id=plan.id, feedback_text=feedback_text)
        db.session.add(fb)
        db.session.commit()
        
        flash("Coach feedback updated!", "success")
    except Exception as e:
        print(f"Feedback error: {e}")
        flash("AI failed to generate feedback.", "error")
        
    return redirect(url_for('plan.view', plan_id=plan.id))

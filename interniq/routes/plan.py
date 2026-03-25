import json
from datetime import datetime
from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from extensions import db
from models.opportunity import Internship
from models.plan import Plan, PlanWeek
from models.progress import Progress
from models.user import UserSkill
from services.matcher import calculate_match
from services.plan_generator import generate_learning_plan_with_claude

plan_bp = Blueprint('plan', __name__)

@plan_bp.route('/generate/<int:internship_id>', methods=['POST'])
@login_required
def generate(internship_id):
    internship = Internship.query.get_or_404(internship_id)
    
    # Check if a plan already exists
    existing_plan = Plan.query.filter_by(user_id=current_user.id, target_type='internship', target_id=internship.id).first()
    if existing_plan:
        flash('You already have a learning plan for this internship.', 'info')
        return redirect(url_for('plan.view', plan_id=existing_plan.id))
        
    today = datetime.utcnow().date()
    days_until = (internship.deadline - today).days
    weeks_available = max(1, days_until // 7)
    
    user_skills = UserSkill.query.filter_by(user_id=current_user.id).all()
    _, _, missing_skills = calculate_match(user_skills, internship.skills_list)
    
    if not missing_skills:
        missing_skills = ["Advanced " + s for s in internship.skills_list[:2]]
        
    levels = [s.level for s in user_skills if s.level]
    exp_level = max(set(levels), key=levels.count) if levels else "beginner"
    
    claude_plan = generate_learning_plan_with_claude(weeks_available, missing_skills, exp_level)
    
    if not claude_plan:
        flash('Failed to generate plan securely. Please try again.', 'error')
        return redirect(url_for('opportunities.internships'))
        
    new_plan = Plan(user_id=current_user.id, target_type='internship', target_id=internship.id)
    db.session.add(new_plan)
    db.session.flush() # Secure ID
    
    for week_data in claude_plan:
        pw = PlanWeek(
            plan_id=new_plan.id,
            week_number=week_data.get('week_number', 1),
            focus_skill=week_data.get('focus_skill', 'General'),
            topics_to_cover=json.dumps(week_data.get('topics_to_cover', [])),
            daily_hours_needed=float(week_data.get('daily_hours_needed', 1.0)),
            free_resources=json.dumps(week_data.get('free_resources', [])),
            milestone=week_data.get('milestone', 'Complete the week'),
            status='Not Started'
        )
        db.session.add(pw)
        
    db.session.commit()
    flash('Personalized Learning Plan Generated!', 'success')
    return redirect(url_for('plan.view', plan_id=new_plan.id))

@plan_bp.route('/view/<int:plan_id>')
@login_required
def view(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    if plan.user_id != current_user.id:
        flash("Unauthorized access.", "error")
        return redirect(url_for('auth.dashboard'))
        
    internship = Internship.query.get(plan.target_id)
    weeks = PlanWeek.query.filter_by(plan_id=plan.id).order_by(PlanWeek.week_number).all()
    
    from models.progress import Progress, AIFeedback

    for w in weeks:
        prog = Progress.query.filter_by(plan_id=plan.id, week_number=w.week_number).first()
        w.status = prog.status if prog else 'Not Started'
        w.progress_hours = prog.hours_logged if prog else 0.0
        w.progress_notes = prog.notes if prog else ''
    
    latest_feedback = AIFeedback.query.filter_by(plan_id=plan.id).order_by(AIFeedback.created_at.desc()).first()
    
    today = datetime.utcnow().date()
    days_left = max(0, (internship.deadline - today).days)
    
    return render_template('plan.html', plan=plan, weeks=weeks, internship=internship, days_left=days_left, latest_feedback=latest_feedback)

@plan_bp.route('/update_week/<int:week_id>', methods=['POST'])
@login_required
def update_week(week_id):
    week = PlanWeek.query.get_or_404(week_id)
    plan = Plan.query.get(week.plan_id)
    if plan.user_id != current_user.id:
        flash("Unauthorized access.", "error")
        return redirect(url_for('auth.dashboard'))
        
    new_status = request.form.get('status')
    if new_status in ['Not Started', 'In Progress', 'Completed']:
        week.status = new_status
        db.session.commit()
        # Ensure we keep the progress table synced for Step 6/7/11 tracking if needed. 
        # For now, plan_weeks status is updated directly as requested by prompt "Mark each week as Not Started/In Progress/Done"
        flash(f"Week {week.week_number} status updated to {new_status}.", 'success')
        
    return redirect(url_for('plan.view', plan_id=plan.id))

from datetime import datetime
from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from extensions import db
from models.plan import Plan, PlanWeek
from models.progress import Progress

progress_bp = Blueprint('progress', __name__)

@progress_bp.route('/log/<int:week_id>', methods=['POST'])
@login_required
def log_progress(week_id):
    week = PlanWeek.query.get_or_404(week_id)
    plan = Plan.query.get_or_404(week.plan_id)
    if plan.user_id != current_user.id:
        flash("Unauthorized access.", "error")
        return redirect(url_for('auth.dashboard'))
        
    status = request.form.get('status')
    try:
        hours = float(request.form.get('hours', 0.0))
    except ValueError:
        hours = 0.0
    notes = request.form.get('notes', '')
    
    if status in ['Not Started', 'In Progress', 'Completed']:
        week.status = status
        
    prog = Progress.query.filter_by(user_id=current_user.id, plan_id=plan.id, week_number=week.week_number).first()
    if not prog:
        prog = Progress(user_id=current_user.id, plan_id=plan.id, week_number=week.week_number)
        db.session.add(prog)
        
    prog.status = status
    prog.hours_logged = hours
    prog.notes = notes
    prog.updated_at = datetime.utcnow()
    
    db.session.commit()
    flash(f"Progress tracked for Week {week.week_number}!", "success")
    
    return redirect(url_for('plan.view', plan_id=plan.id))

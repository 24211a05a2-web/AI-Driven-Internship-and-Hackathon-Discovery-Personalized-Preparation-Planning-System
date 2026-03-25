from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db, bcrypt
from models.user import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email address already registered.', 'error')
            return redirect(url_for('auth.register'))
            
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(name=name, email=email, password_hash=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Logged in successfully.', 'success')
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('auth.dashboard'))
        else:
            flash('Login Unsuccessful. Please check email and password.', 'error')
            
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/dashboard')
@login_required
def dashboard():
    from models.plan import PlanWeek, Plan
    from models.progress import Progress, WeakArea
    from models.user import UserSkill
    from datetime import datetime, timedelta

    total_weeks = PlanWeek.query.join(Plan).filter(Plan.user_id == current_user.id).count()
    completed = PlanWeek.query.join(Plan).filter(Plan.user_id == current_user.id, PlanWeek.status == 'Completed').count()
    completion_pct = int((completed / total_weeks * 100)) if total_weeks > 0 else 0
    
    prog_entries = Progress.query.filter_by(user_id=current_user.id).order_by(Progress.updated_at.desc()).all()
    progress_dates = [p.updated_at.date() for p in prog_entries if p.updated_at]
    
    streak = 0
    if progress_dates:
        today = datetime.utcnow().date()
        current_date = today
        unique_dates = sorted(list(set(progress_dates)), reverse=True)
        if unique_dates and (unique_dates[0] == today or unique_dates[0] == today - timedelta(days=1)):
            for d in unique_dates:
                if d == current_date or d == current_date - timedelta(days=1):
                    streak += 1
                    current_date = d
                else:
                    break

    skills_count = UserSkill.query.filter_by(user_id=current_user.id).count()
    weak_areas = WeakArea.query.filter_by(user_id=current_user.id).order_by(WeakArea.id.desc()).limit(6).all()

    latest_plan = Plan.query.filter_by(user_id=current_user.id).order_by(Plan.id.desc()).first()
    chart_data = []
    if latest_plan:
        weeks = PlanWeek.query.filter_by(plan_id=latest_plan.id).order_by(PlanWeek.week_number).all()
        for w in weeks:
            prog = Progress.query.filter_by(plan_id=latest_plan.id, week_number=w.week_number).first()
            actual = prog.hours_logged if prog else 0
            chart_data.append({
                'week': w.week_number,
                'planned': round((w.daily_hours_needed or 0) * 7.0, 1),
                'actual': actual
            })

    return render_template('dashboard.html', user=current_user,
                           completion_pct=completion_pct,
                           streak=streak,
                           skills_count=skills_count,
                           chart_data=chart_data,
                           progress_dates=[d.isoformat() for d in progress_dates],
                           weak_areas=weak_areas)

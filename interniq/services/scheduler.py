from apscheduler.schedulers.background import BackgroundScheduler
from models.user import User, Reminder
from models.plan import Plan
from models.progress import Progress
import datetime
from extensions import db

scheduler = BackgroundScheduler()

def check_daily_progress(app):
    with app.app_context():
        users = User.query.all()
        today = datetime.datetime.utcnow().date()
        yesterday_start = datetime.datetime.combine(today - datetime.timedelta(days=1), datetime.time.min)
        
        for u in users:
            # Does user have an active plan?
            active_plan = Plan.query.filter_by(user_id=u.id).order_by(Plan.id.desc()).first()
            if not active_plan:
                continue
            
            # Did they log progress loosely in the last 24h?
            recent_progress = Progress.query.filter(
                Progress.user_id == u.id,
                Progress.updated_at >= yesterday_start
            ).first()
            
            if not recent_progress:
                msg = "You haven't logged any study hours today! Keep your momentum going and study a little bit to maintain your streak."
                
                # Check for duplicate unread reminders today
                existing = Reminder.query.filter(
                    Reminder.user_id == u.id,
                    Reminder.created_at >= yesterday_start,
                    Reminder.is_read == False
                ).first()
                
                if not existing:
                    r = Reminder(user_id=u.id, message=msg)
                    db.session.add(r)
                    
        db.session.commit()

def init_scheduler(app):
    # Schedules logic to run every evening
    scheduler.add_job(func=lambda: check_daily_progress(app), trigger="cron", hour=18)
    if not scheduler.running:
        scheduler.start()

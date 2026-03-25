from flask import Blueprint, jsonify, current_app
from flask_login import login_required, current_user
from extensions import db
from models.user import Reminder

reminders_bp = Blueprint('reminders', __name__)

@reminders_bp.route('/api/get')
@login_required
def get_reminders():
    rems = Reminder.query.filter_by(user_id=current_user.id, is_read=False).order_by(Reminder.created_at.desc()).all()
    return jsonify([{"id": r.id, "message": r.message, "created_at": r.created_at.isoformat()} for r in rems])

@reminders_bp.route('/api/read/<int:rem_id>', methods=['POST'])
@login_required
def read_reminder(rem_id):
    r = Reminder.query.get(rem_id)
    if r and r.user_id == current_user.id:
        r.is_read = True
        db.session.commit()
        return jsonify({"success": True})
    return jsonify({"error": "Not found"}), 404

@reminders_bp.route('/api/trigger', methods=['POST'])
@login_required
def trigger_reminders():
    # Helper to instantly trigger the AP scheduler logic natively without waiting 24hrs
    from services.scheduler import check_daily_progress
    check_daily_progress(current_app)
    return jsonify({"success": True, "message": "Manual cron job executed."})

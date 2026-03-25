from extensions import db
from datetime import datetime
import json

class Plan(db.Model):
    __tablename__ = 'plans'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    target_type = db.Column(db.String(50), nullable=False) # 'internship' or 'hackathon'
    target_id = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    weeks = db.relationship('PlanWeek', backref='plan', lazy=True, cascade="all, delete-orphan")

class PlanWeek(db.Model):
    __tablename__ = 'plan_weeks'
    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('plans.id'), nullable=False)
    week_number = db.Column(db.Integer, nullable=False)
    focus_skill = db.Column(db.String(100))
    topics_to_cover = db.Column(db.Text) # JSON list
    daily_hours_needed = db.Column(db.Float)
    free_resources = db.Column(db.Text) # JSON list
    milestone = db.Column(db.String(300))
    status = db.Column(db.String(20), default='Not Started') # Not Started, In Progress, Completed

    @property
    def topics_list(self):
        return json.loads(self.topics_to_cover) if self.topics_to_cover else []

    @property
    def resources_list(self):
        return json.loads(self.free_resources) if self.free_resources else []

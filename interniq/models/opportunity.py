from extensions import db
import json

class Internship(db.Model):
    __tablename__ = 'internships'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(100), nullable=False)
    # Storing JSON array as string for SQLite compatibility
    skills_required = db.Column(db.Text, nullable=False) 
    deadline = db.Column(db.Date, nullable=False)
    duration_weeks = db.Column(db.Integer, nullable=False)
    domain = db.Column(db.String(100))
    difficulty = db.Column(db.String(50))

    @property
    def skills_list(self):
        return json.loads(self.skills_required) if self.skills_required else []

class Hackathon(db.Model):
    __tablename__ = 'hackathons'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    theme = db.Column(db.String(200))
    skills_required = db.Column(db.Text, nullable=False)
    date = db.Column(db.Date, nullable=False)
    platform = db.Column(db.String(100))
    prize = db.Column(db.String(200))

    @property
    def skills_list(self):
        return json.loads(self.skills_required) if self.skills_required else []

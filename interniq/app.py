from flask import Flask
from config import Config
from extensions import db, login_manager, bcrypt
from models import User

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize flask extensions
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    # Login Manager configurations
    # We will define the auth.login view in Step 2.
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from routes.auth import auth_bp
    from routes.cv import cv_bp
    from routes.opportunities import opportunities_bp
    from routes.plan import plan_bp
    from routes.progress import progress_bp
    from routes.chatbot import chatbot_bp
    from routes.predictor import predictor_bp
    from routes.reminders import reminders_bp
    from routes.feedback import feedback_bp
    from routes.exam import exam_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(cv_bp, url_prefix='/cv')
    app.register_blueprint(opportunities_bp, url_prefix='/opportunities')
    app.register_blueprint(plan_bp, url_prefix='/plan')
    app.register_blueprint(progress_bp, url_prefix='/progress')
    app.register_blueprint(chatbot_bp, url_prefix='/chatbot')
    app.register_blueprint(predictor_bp, url_prefix='/predictor')
    app.register_blueprint(reminders_bp, url_prefix='/reminders')
    app.register_blueprint(feedback_bp, url_prefix='/feedback')
    app.register_blueprint(exam_bp, url_prefix='/exam')

    import os
    from services.scheduler import init_scheduler
    
    # Strictly bind to Werkzeug Main or Gunicorn to avoid double-spawn ticks
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true" or not app.debug:
        init_scheduler(app)

    @app.route('/')
    def index():
        from flask import redirect, url_for
        return redirect(url_for('auth.login'))

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        # Create all database tables based on models
        db.create_all()
    app.run(debug=True)

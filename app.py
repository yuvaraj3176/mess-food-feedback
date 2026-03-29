"""
Mess Food Feedback System — Main Application.
Entry point for the Flask web application.
"""
from flask import Flask, render_template
from flask_login import LoginManager
from flask_mail import Mail
from flask_socketio import SocketIO
from config import config
from models import db, User

# Initialize extensions
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

mail = Mail()
socketio = SocketIO(async_mode='threading')


def create_app(config_name='default'):
    """Application factory — creates and configures the Flask app."""
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    socketio.init_app(app, cors_allowed_origins='*')

    # User loader for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register blueprints
    from routes.auth import auth_bp
    from routes.feedback import feedback_bp
    from routes.menu import menu_bp
    from routes.dashboard import dashboard_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(feedback_bp, url_prefix='/feedback')
    app.register_blueprint(menu_bp, url_prefix='/menu')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(api_bp, url_prefix='/api')

    # Home route
    @app.route('/')
    def index():
        return render_template('index.html')

    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return render_template('base.html', error_code=404,
                               error_message='Page not found'), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template('base.html', error_code=500,
                               error_message='Internal server error'), 500

    # Create database tables
    with app.app_context():
        db.create_all()

    return app


# Create app instance
app = create_app('development')

if __name__ == '__main__':
    print('\n🍽️  Mess Food Feedback System')
    print('=' * 40)
    print('🌐 Server running at: http://localhost:5000')
    print('📊 Dashboard: http://localhost:5000/dashboard')
    print('🔌 SocketIO enabled for real-time updates')
    print('📧 Email mode: Console (demo)')
    print('=' * 40 + '\n')
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)

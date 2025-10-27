"""
Adaptive AI Tutor - Modular Architecture
Main application entry point
"""

from flask import Flask, render_template
from extensions import db, login_manager, socketio
import os
from datetime import datetime

# Import core system
from core.base_module import registry
from core.models import User, Learner, Instructor, Topic

# Import modules
from modules.ell.ell_module import ELLModule, set_ell_data
# Uncomment to enable aquaponics module:
# from modules.aquaponics.aquaponics_module import AquaponicsModule


def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///ell_tutor.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['GEMINI_API_KEY'] = os.environ.get('GEMINI_API_KEY', '')
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    socketio.init_app(app)
    
    # Register modules
    with app.app_context():
        # Register ELL module (always enabled)
        ell_module = ELLModule()
        registry.register(ell_module)
        ell_module.initialize(app)
        
        # Uncomment to enable aquaponics module:
        # aqua_module = AquaponicsModule()
        # registry.register(aqua_module)
        # aqua_module.initialize(app)
        
        app.logger.info(f"Registered modules: {', '.join(registry.get_module_ids())}")
    
    # Register blueprints
    from blueprints.auth import auth_bp
    from blueprints.student import student_bp
    from blueprints.teacher import teacher_bp
    from blueprints.api import api_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(teacher_bp, url_prefix='/teacher')
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Home route
    @app.route('/')
    def index():
        return render_template('index.html')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return render_template('404.html'), 404
    
    @app.errorhandler(500)
    def server_error(e):
        return render_template('500.html'), 500
    
    # Template filters
    @app.template_filter('datetime')
    def format_datetime(value):
        if value is None:
            return ""
        return value.strftime('%Y-%m-%d %H:%M')
    
    return app


def initialize_demo_data(app):
    """
    Create demo accounts for testing.
    
    This creates:
    - A teacher account
    - A student account with ELL profile
    """
    with app.app_context():
        from werkzeug.security import generate_password_hash
        
        # Create tables
        print("Creating database tables...")
        db.create_all()
        
        # Create test teacher
        teacher_user = User.query.filter_by(username='teacher_demo').first()
        if not teacher_user:
            print("Creating test teacher account...")
            teacher_user = User(
                username='teacher_demo',
                email='teacher@demo.com',
                password_hash=generate_password_hash('teacher123'),
                role='instructor',
                full_name='Demo Teacher',
                active_module='ell'
            )
            db.session.add(teacher_user)
            db.session.flush()
            
            teacher = Instructor(
                user_id=teacher_user.id,
                organization='Demo Elementary School'
            )
            db.session.add(teacher)
            db.session.commit()
        
        # Create test student
        student_user = User.query.filter_by(username='student_demo').first()
        if not student_user:
            print("Creating test student account...")
            student_user = User(
                username='student_demo',
                email='student@demo.com',
                password_hash=generate_password_hash('student123'),
                role='learner',
                full_name='Demo Student',
                active_module='ell'
            )
            db.session.add(student_user)
            db.session.flush()
            
            student = Learner(
                user_id=student_user.id,
                instructor_id=teacher_user.id,
                learning_goals='Improve English language skills'
            )
            db.session.add(student)
            db.session.flush()
            
            # Set ELL-specific data using the module helper
            set_ell_data(
                student,
                grade_level='3',
                native_language='Spanish',
                proficiency_level='Developing'
            )
            
            # Add sample topics
            topics = [
                Topic(learner_id=student.id, topic_name='Soccer', is_active=True),
                Topic(learner_id=student.id, topic_name='Animals', is_active=True),
                Topic(learner_id=student.id, topic_name='Video Games', is_active=False)
            ]
            for topic in topics:
                db.session.add(topic)
            
            db.session.commit()
        
        print("\n" + "="*50)
        print("✅ Setup Complete!")
        print("="*50)
        print("\nTest Accounts:")
        print("  Teacher - Username: teacher_demo, Password: teacher123")
        print("  Student - Username: student_demo, Password: student123")
        print("\nRegistered Modules:")
        for module in registry.list_modules():
            print(f"  - {module.name} ({module.module_id}) v{module.version}")
        print("\nStarting server...")
        print("Access the app at: http://localhost:5001")
        print("="*50 + "\n")


if __name__ == '__main__':
    from dotenv import load_dotenv
    load_dotenv()
    
    app = create_app()
    
    # Initialize demo data
    initialize_demo_data(app)
    
    # Run with SocketIO
    socketio.run(app, debug=True, host='0.0.0.0', port=5001)

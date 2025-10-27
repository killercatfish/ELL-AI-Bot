"""
Core Models - Domain-Agnostic Database Models

These models work for ANY learning domain.
Domain-specific extensions go in module folders (modules/ell/models.py, etc.)
"""

from extensions import db, login_manager
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    """
    Base user model - works for any domain.
    
    Role can be:
    - 'learner': Someone learning (student, farmer, hobbyist, etc.)
    - 'instructor': Someone teaching (teacher, mentor, expert, etc.)
    - 'admin': System administrator
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'learner', 'instructor', 'admin'
    full_name = db.Column(db.String(120), nullable=False)
    
    # Module selection - which learning domain is this user in?
    active_module = db.Column(db.String(50), default='ell')  # 'ell', 'aquaponics', etc.
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    learner = db.relationship('Learner', backref='user', uselist=False, 
                             cascade='all, delete-orphan', foreign_keys='Learner.user_id')
    instructor = db.relationship('Instructor', backref='user', uselist=False,
                                cascade='all, delete-orphan', foreign_keys='Instructor.user_id')
    
    def set_password(self, password):
        """Hash and set password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password."""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class Learner(db.Model):
    """
    Base learner profile - works for any domain.
    
    Domain-specific fields are added via module extensions.
    Examples:
    - ELL: native_language, proficiency_level
    - Aquaponics: experience_level, system_type
    - STEM: grade_level, subject_focus
    """
    __tablename__ = 'learners'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    instructor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Domain-agnostic fields
    learning_goals = db.Column(db.Text)
    notes = db.Column(db.Text)  # Instructor notes
    
    # JSON field for module-specific data
    # Example: {'ell': {'proficiency': 'intermediate', 'native_language': 'Spanish'}}
    module_data = db.Column(db.JSON, default=dict)
    
    # Relationships
    conversations = db.relationship('Conversation', backref='learner', cascade='all, delete-orphan')
    topics = db.relationship('Topic', backref='learner', cascade='all, delete-orphan')
    assessments = db.relationship('Assessment', backref='learner', cascade='all, delete-orphan')


class Instructor(db.Model):
    """
    Base instructor profile - works for any domain.
    
    Can be a teacher, mentor, expert, guide, etc.
    """
    __tablename__ = 'instructors'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Domain-agnostic fields
    organization = db.Column(db.String(200))  # School, farm, institution, etc.
    bio = db.Column(db.Text)
    
    # JSON field for module-specific data
    module_data = db.Column(db.JSON, default=dict)
    
    # Relationships
    lesson_focuses = db.relationship('LessonFocus', backref='instructor', cascade='all, delete-orphan')


class Topic(db.Model):
    """
    Learner interests/topics for personalized learning.
    
    Works for any domain:
    - ELL: 'Soccer', 'Animals', 'Video Games'
    - Aquaponics: 'Herbs', 'Tilapia', 'NFT Systems'
    - STEM: 'Robotics', 'Chemistry', 'Coding'
    """
    __tablename__ = 'topics'
    
    id = db.Column(db.Integer, primary_key=True)
    learner_id = db.Column(db.Integer, db.ForeignKey('learners.id'), nullable=False)
    topic_name = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class LessonFocus(db.Model):
    """
    Current lesson focus set by instructor.
    
    Domain-specific fields go in module_data JSON.
    """
    __tablename__ = 'lesson_focuses'
    
    id = db.Column(db.Integer, primary_key=True)
    instructor_id = db.Column(db.Integer, db.ForeignKey('instructors.id'), nullable=False)
    module_id = db.Column(db.String(50), nullable=False)  # Which module this lesson is for
    
    # Domain-agnostic fields
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    instructions = db.Column(db.Text)
    
    # JSON field for module-specific data
    # Example for ELL: {'wida_domain': 'Speaking', 'wida_level': 'Level 3'}
    # Example for Aquaponics: {'focus_area': 'pH Management', 'skill_level': 'Intermediate'}
    module_data = db.Column(db.JSON, default=dict)
    
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Conversation(db.Model):
    """
    Conversation session between learner and AI.
    
    Completely domain-agnostic.
    """
    __tablename__ = 'conversations'
    
    id = db.Column(db.Integer, primary_key=True)
    learner_id = db.Column(db.Integer, db.ForeignKey('learners.id'), nullable=False)
    module_id = db.Column(db.String(50), nullable=False)  # Which module this conversation uses
    session_id = db.Column(db.String(100), unique=True, nullable=False)
    
    topic = db.Column(db.String(200))
    lesson_focus_id = db.Column(db.Integer, db.ForeignKey('lesson_focuses.id'))
    
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime)
    
    # Relationships
    messages = db.relationship('Message', backref='conversation', 
                              cascade='all, delete-orphan', 
                              order_by='Message.timestamp')
    assessment = db.relationship('Assessment', backref='conversation', 
                                uselist=False, cascade='all, delete-orphan')


class Message(db.Model):
    """
    Individual messages in a conversation.
    
    Completely domain-agnostic.
    """
    __tablename__ = 'messages'
    
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.id'), nullable=False)
    
    role = db.Column(db.String(20), nullable=False)  # 'learner' or 'ai'
    content = db.Column(db.Text, nullable=False)
    
    # Optional fields
    audio_transcript = db.Column(db.Text)  # If speech-to-text was used
    metadata = db.Column(db.JSON, default=dict)  # Module-specific metadata
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


class Assessment(db.Model):
    """
    AI assessment of learner performance.
    
    Scores are stored as JSON to accommodate different modules having
    different assessment criteria.
    """
    __tablename__ = 'assessments'
    
    id = db.Column(db.Integer, primary_key=True)
    learner_id = db.Column(db.Integer, db.ForeignKey('learners.id'), nullable=False)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.id'), nullable=False)
    module_id = db.Column(db.String(50), nullable=False)
    
    # Overall score (0-100)
    overall_score = db.Column(db.Float)
    
    # Module-specific scores stored as JSON
    # Example for ELL: {'vocabulary': 85, 'grammar': 75, 'fluency': 90}
    # Example for Aquaponics: {'problem_solving': 80, 'systems_thinking': 85}
    scores = db.Column(db.JSON, default=dict)
    
    # Feedback
    strengths = db.Column(db.Text)
    areas_for_improvement = db.Column(db.Text)
    recommendations = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

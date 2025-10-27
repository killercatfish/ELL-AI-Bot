"""
Database models for ELL Tutor application
"""
from extensions import db, login_manager
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# Remove this line:
# from app import db, login_manager

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    """Base user model for both teachers and students"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'teacher' or 'student'
    full_name = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships - specify foreign_keys to avoid ambiguity
    student = db.relationship('Student', backref='user', uselist=False, cascade='all, delete-orphan', foreign_keys='Student.user_id')
    teacher = db.relationship('Teacher', backref='user', uselist=False, cascade='all, delete-orphan', foreign_keys='Teacher.user_id')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class Teacher(db.Model):
    """Teacher profile"""
    __tablename__ = 'teachers'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    school_name = db.Column(db.String(200))
    
    # Relationships
    lesson_focuses = db.relationship('LessonFocus', backref='teacher', cascade='all, delete-orphan')

class Student(db.Model):
    """Student profile with ELL-specific information"""
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # ELL-specific fields
    grade_level = db.Column(db.String(10))
    native_language = db.Column(db.String(50))
    proficiency_level = db.Column(db.String(50))  # Based on WIDA levels
    
    # Relationships
    conversations = db.relationship('Conversation', backref='student', cascade='all, delete-orphan')
    topics = db.relationship('Topic', backref='student', cascade='all, delete-orphan')
    assessments = db.relationship('Assessment', backref='student', cascade='all, delete-orphan')

class Topic(db.Model):
    """Student interests/topics for personalized lessons"""
    __tablename__ = 'topics'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    topic_name = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class LessonFocus(db.Model):
    """Current lesson focus set by teacher"""
    __tablename__ = 'lesson_focuses'
    
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'), nullable=False)
    
    # WIDA Standards alignment
    wida_domain = db.Column(db.String(50))  # Speaking, Listening, Reading, Writing
    wida_level = db.Column(db.String(50))   # Level 1-6
    skill_focus = db.Column(db.Text)        # Specific skill being worked on
    
    # Lesson parameters
    lesson_topic = db.Column(db.String(200))
    instructions = db.Column(db.Text)
    
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Conversation(db.Model):
    """Conversation sessions between student and AI"""
    __tablename__ = 'conversations'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    session_id = db.Column(db.String(100), unique=True, nullable=False)
    
    topic = db.Column(db.String(200))
    lesson_focus_id = db.Column(db.Integer, db.ForeignKey('lesson_focuses.id'))
    
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime)
    
    # Relationships
    messages = db.relationship('Message', backref='conversation', cascade='all, delete-orphan', order_by='Message.timestamp')
    assessment = db.relationship('Assessment', backref='conversation', uselist=False, cascade='all, delete-orphan')

class Message(db.Model):
    """Individual messages in a conversation"""
    __tablename__ = 'messages'
    
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.id'), nullable=False)
    
    role = db.Column(db.String(20), nullable=False)  # 'student' or 'ai'
    content = db.Column(db.Text, nullable=False)
    
    # For student messages
    audio_transcript = db.Column(db.Text)  # If speech-to-text was used
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Assessment(db.Model):
    """AI assessment of student performance"""
    __tablename__ = 'assessments'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.id'), nullable=False)
    
    # Assessment metrics
    vocabulary_score = db.Column(db.Float)
    grammar_score = db.Column(db.Float)
    fluency_score = db.Column(db.Float)
    comprehension_score = db.Column(db.Float)
    overall_score = db.Column(db.Float)
    
    # Feedback
    strengths = db.Column(db.Text)
    areas_for_improvement = db.Column(db.Text)
    recommendations = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
"""
Student blueprint - student interface for AI tutoring
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import Student, Conversation, Message, Topic, LessonFocus, Teacher
from app import db
import uuid
from datetime import datetime

student_bp = Blueprint('student', __name__)

def require_student(f):
    """Decorator to ensure user is a student"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'student':
            flash('Access denied. Students only.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@student_bp.route('/dashboard')
@login_required
@require_student
def dashboard():
    """Student main dashboard"""
    student = Student.query.filter_by(user_id=current_user.id).first()
    
    # Get active lesson focus from teacher
    lesson_focus = None
    if student.teacher_id:
        teacher = Teacher.query.filter_by(user_id=student.teacher_id).first()
        if teacher:
            lesson_focus = LessonFocus.query.filter_by(
                teacher_id=teacher.id, 
                is_active=True
            ).order_by(LessonFocus.updated_at.desc()).first()
    
    # Get student topics
    topics = Topic.query.filter_by(student_id=student.id, is_active=True).all()
    
    # Get recent conversations
    recent_conversations = Conversation.query.filter_by(
        student_id=student.id
    ).order_by(Conversation.started_at.desc()).limit(5).all()
    
    return render_template('student/dashboard.html',
                         student=student,
                         lesson_focus=lesson_focus,
                         topics=topics,
                         recent_conversations=recent_conversations)

@student_bp.route('/practice')
@login_required
@require_student
def practice():
    """Start a new practice session"""
    student = Student.query.filter_by(user_id=current_user.id).first()
    
    # Create new conversation
    session_id = str(uuid.uuid4())
    conversation = Conversation(
        student_id=student.id,
        session_id=session_id,
        started_at=datetime.utcnow()
    )
    
    # Get lesson focus if available
    if student.teacher_id:
        teacher = Teacher.query.filter_by(user_id=student.teacher_id).first()
        if teacher:
            lesson_focus = LessonFocus.query.filter_by(
                teacher_id=teacher.id,
                is_active=True
            ).order_by(LessonFocus.updated_at.desc()).first()
            
            if lesson_focus:
                conversation.lesson_focus_id = lesson_focus.id
                conversation.topic = lesson_focus.lesson_topic
    
    db.session.add(conversation)
    db.session.commit()
    
    return redirect(url_for('student.conversation', session_id=session_id))

@student_bp.route('/conversation/<session_id>')
@login_required
@require_student
def conversation(session_id):
    """Active conversation interface"""
    student = Student.query.filter_by(user_id=current_user.id).first()
    conversation = Conversation.query.filter_by(
        session_id=session_id,
        student_id=student.id
    ).first()
    
    if not conversation:
        flash('Conversation not found.', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Get lesson focus details
    lesson_focus = None
    if conversation.lesson_focus_id:
        lesson_focus = LessonFocus.query.get(conversation.lesson_focus_id)
    
    # Get student topics for topic selection
    topics = Topic.query.filter_by(student_id=student.id, is_active=True).all()
    
    return render_template('student/conversation.html',
                         conversation=conversation,
                         lesson_focus=lesson_focus,
                         student=student,
                         topics=topics)

@student_bp.route('/history')
@login_required
@require_student
def history():
    """View conversation history"""
    student = Student.query.filter_by(user_id=current_user.id).first()
    
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    conversations = Conversation.query.filter_by(
        student_id=student.id
    ).order_by(Conversation.started_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('student/history.html',
                         conversations=conversations,
                         student=student)

@student_bp.route('/conversation/<session_id>/view')
@login_required
@require_student
def view_conversation(session_id):
    """View a past conversation"""
    student = Student.query.filter_by(user_id=current_user.id).first()
    conversation = Conversation.query.filter_by(
        session_id=session_id,
        student_id=student.id
    ).first()
    
    if not conversation:
        flash('Conversation not found.', 'error')
        return redirect(url_for('student.history'))
    
    return render_template('student/view_conversation.html',
                         conversation=conversation,
                         student=student)

@student_bp.route('/profile')
@login_required
@require_student
def profile():
    """Student profile and settings"""
    student = Student.query.filter_by(user_id=current_user.id).first()
    topics = Topic.query.filter_by(student_id=student.id).all()
    
    return render_template('student/profile.html',
                         student=student,
                         topics=topics)

@student_bp.route('/topics/add', methods=['POST'])
@login_required
@require_student
def add_topic():
    """Add a new topic of interest"""
    student = Student.query.filter_by(user_id=current_user.id).first()
    topic_name = request.form.get('topic_name', '').strip()
    
    if topic_name:
        topic = Topic(
            student_id=student.id,
            topic_name=topic_name,
            is_active=True
        )
        db.session.add(topic)
        db.session.commit()
        flash(f'Topic "{topic_name}" added!', 'success')
    
    return redirect(url_for('student.profile'))

@student_bp.route('/topics/<int:topic_id>/toggle', methods=['POST'])
@login_required
@require_student
def toggle_topic(topic_id):
    """Toggle topic active status"""
    student = Student.query.filter_by(user_id=current_user.id).first()
    topic = Topic.query.filter_by(id=topic_id, student_id=student.id).first()
    
    if topic:
        topic.is_active = not topic.is_active
        db.session.commit()
        return jsonify({'success': True, 'is_active': topic.is_active})
    
    return jsonify({'success': False}), 404
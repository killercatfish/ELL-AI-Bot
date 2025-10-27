"""
Teacher blueprint - teacher dashboard and management
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import User, Teacher, Student, LessonFocus, Conversation, Message, Assessment
from app import db
from datetime import datetime, timedelta
from sqlalchemy import func

teacher_bp = Blueprint('teacher', __name__)

def require_teacher(f):
    """Decorator to ensure user is a teacher"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'teacher':
            flash('Access denied. Teachers only.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@teacher_bp.route('/dashboard')
@login_required
@require_teacher
def dashboard():
    """Teacher main dashboard"""
    teacher = Teacher.query.filter_by(user_id=current_user.id).first()
    
    # Get all students assigned to this teacher
    students = Student.query.filter_by(teacher_id=current_user.id).all()
    
    # Get current lesson focus
    current_lesson = LessonFocus.query.filter_by(
        teacher_id=teacher.id,
        is_active=True
    ).order_by(LessonFocus.updated_at.desc()).first()
    
    # Get recent activity (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_conversations = db.session.query(Conversation).join(Student).filter(
        Student.teacher_id == current_user.id,
        Conversation.started_at >= week_ago
    ).order_by(Conversation.started_at.desc()).limit(10).all()
    
    # Statistics
    total_students = len(students)
    active_students = db.session.query(func.count(func.distinct(Conversation.student_id))).join(Student).filter(
        Student.teacher_id == current_user.id,
        Conversation.started_at >= week_ago
    ).scalar() or 0
    
    total_conversations = db.session.query(func.count(Conversation.id)).join(Student).filter(
        Student.teacher_id == current_user.id,
        Conversation.started_at >= week_ago
    ).scalar() or 0
    
    return render_template('teacher/dashboard.html',
                         teacher=teacher,
                         students=students,
                         current_lesson=current_lesson,
                         recent_conversations=recent_conversations,
                         total_students=total_students,
                         active_students=active_students,
                         total_conversations=total_conversations)

@teacher_bp.route('/students')
@login_required
@require_teacher
def students():
    """View all students"""
    students = Student.query.filter_by(teacher_id=current_user.id).all()
    
    # Add statistics for each student
    student_stats = []
    for student in students:
        total_convos = Conversation.query.filter_by(student_id=student.id).count()
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_convos = Conversation.query.filter(
            Conversation.student_id == student.id,
            Conversation.started_at >= week_ago
        ).count()
        
        student_stats.append({
            'student': student,
            'total_conversations': total_convos,
            'recent_conversations': recent_convos
        })
    
    return render_template('teacher/students.html', student_stats=student_stats)

@teacher_bp.route('/students/<int:student_id>')
@login_required
@require_teacher
def student_detail(student_id):
    """View detailed student information"""
    student = Student.query.get_or_404(student_id)
    
    # Verify this is the teacher's student
    if student.teacher_id != current_user.id:
        flash('Access denied.', 'error')
        return redirect(url_for('teacher.students'))
    
    # Get conversations
    conversations = Conversation.query.filter_by(
        student_id=student.id
    ).order_by(Conversation.started_at.desc()).limit(20).all()
    
    # Get assessments
    assessments = Assessment.query.filter_by(
        student_id=student.id
    ).order_by(Assessment.created_at.desc()).limit(10).all()
    
    return render_template('teacher/student_detail.html',
                         student=student,
                         conversations=conversations,
                         assessments=assessments)

@teacher_bp.route('/lesson-focus', methods=['GET', 'POST'])
@login_required
@require_teacher
def lesson_focus():
    """Manage lesson focus/standards"""
    teacher = Teacher.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'POST':
        # Deactivate previous lesson focuses
        LessonFocus.query.filter_by(teacher_id=teacher.id, is_active=True).update({
            'is_active': False
        })
        
        # Create new lesson focus
        new_focus = LessonFocus(
            teacher_id=teacher.id,
            wida_domain=request.form.get('wida_domain'),
            wida_level=request.form.get('wida_level'),
            skill_focus=request.form.get('skill_focus'),
            lesson_topic=request.form.get('lesson_topic'),
            instructions=request.form.get('instructions'),
            is_active=True
        )
        
        db.session.add(new_focus)
        db.session.commit()
        
        flash('Lesson focus updated successfully!', 'success')
        return redirect(url_for('teacher.lesson_focus'))
    
    # Get current and past lesson focuses
    current_focus = LessonFocus.query.filter_by(
        teacher_id=teacher.id,
        is_active=True
    ).first()
    
    past_focuses = LessonFocus.query.filter_by(
        teacher_id=teacher.id,
        is_active=False
    ).order_by(LessonFocus.updated_at.desc()).limit(10).all()
    
    return render_template('teacher/lesson_focus.html',
                         current_focus=current_focus,
                         past_focuses=past_focuses)

@teacher_bp.route('/lesson-focus/<int:focus_id>/activate', methods=['POST'])
@login_required
@require_teacher
def activate_lesson_focus(focus_id):
    """Reactivate a previous lesson focus"""
    teacher = Teacher.query.filter_by(user_id=current_user.id).first()
    focus = LessonFocus.query.get_or_404(focus_id)
    
    if focus.teacher_id != teacher.id:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    # Deactivate all other focuses
    LessonFocus.query.filter_by(teacher_id=teacher.id).update({'is_active': False})
    
    # Activate this one
    focus.is_active = True
    focus.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'success': True})

@teacher_bp.route('/live-monitor')
@login_required
@require_teacher
def live_monitor():
    """Live monitoring of student activity"""
    teacher = Teacher.query.filter_by(user_id=current_user.id).first()
    students = Student.query.filter_by(teacher_id=current_user.id).all()
    
    # Get active conversations (started in last hour, not ended)
    hour_ago = datetime.utcnow() - timedelta(hours=1)
    active_conversations = db.session.query(Conversation).join(Student).filter(
        Student.teacher_id == current_user.id,
        Conversation.started_at >= hour_ago,
        Conversation.ended_at == None
    ).all()
    
    return render_template('teacher/live_monitor.html',
                         students=students,
                         active_conversations=active_conversations)

@teacher_bp.route('/reports')
@login_required
@require_teacher
def reports():
    """Generate and view reports"""
    teacher = Teacher.query.filter_by(user_id=current_user.id).first()
    
    # Get date range from query params
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if not start_date:
        start_date = (datetime.utcnow() - timedelta(days=30)).strftime('%Y-%m-%d')
    if not end_date:
        end_date = datetime.utcnow().strftime('%Y-%m-%d')
    
    start_dt = datetime.strptime(start_date, '%Y-%m-%d')
    end_dt = datetime.strptime(end_date, '%Y-%m-%d')
    
    # Aggregate statistics
    students = Student.query.filter_by(teacher_id=current_user.id).all()
    report_data = []
    
    for student in students:
        conversations = Conversation.query.filter(
            Conversation.student_id == student.id,
            Conversation.started_at >= start_dt,
            Conversation.started_at <= end_dt
        ).all()
        
        total_messages = sum(len(conv.messages) for conv in conversations)
        
        assessments = Assessment.query.filter(
            Assessment.student_id == student.id,
            Assessment.created_at >= start_dt,
            Assessment.created_at <= end_dt
        ).all()
        
        avg_score = None
        if assessments:
            scores = [a.overall_score for a in assessments if a.overall_score]
            if scores:
                avg_score = sum(scores) / len(scores)
        
        report_data.append({
            'student': student,
            'conversation_count': len(conversations),
            'message_count': total_messages,
            'assessment_count': len(assessments),
            'average_score': avg_score
        })
    
    return render_template('teacher/reports.html',
                         report_data=report_data,
                         start_date=start_date,
                         end_date=end_date)

@teacher_bp.route('/conversation/<session_id>/view')
@login_required
@require_teacher
def view_conversation(session_id):
    """View a student conversation"""
    conversation = Conversation.query.filter_by(session_id=session_id).first_or_404()
    
    # Verify this is one of the teacher's students
    if conversation.student.teacher_id != current_user.id:
        flash('Access denied.', 'error')
        return redirect(url_for('teacher.dashboard'))
    
    return render_template('teacher/view_conversation.html',
                         conversation=conversation)
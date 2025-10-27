"""
API blueprint - handles AI interactions and real-time updates
"""
from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
from flask_socketio import emit, join_room, leave_room
from models import Student, Conversation, Message, LessonFocus, Assessment, Topic
from app import db, socketio
import google.generativeai as genai
from datetime import datetime
import json
import os

api_bp = Blueprint('api', __name__)

def get_ai_system_prompt(student, lesson_focus, topic=None):
    """Generate system prompt for AI tutor"""
    base_prompt = f"""You are an adaptive AI English tutor for English Language Learners (ELL students). 

STUDENT PROFILE:
- Name: {student.user.full_name}
- Grade Level: {student.grade_level}
- Native Language: {student.native_language}
- Current Proficiency: {student.proficiency_level}
"""
    
    if lesson_focus:
        base_prompt += f"""
CURRENT LESSON FOCUS:
- WIDA Domain: {lesson_focus.wida_domain}
- WIDA Level: {lesson_focus.wida_level}
- Skill Focus: {lesson_focus.skill_focus}
- Lesson Topic: {lesson_focus.lesson_topic}
- Teacher Instructions: {lesson_focus.instructions}
"""
    
    if topic:
        base_prompt += f"\nSTUDENT INTEREST: Incorporate the topic of '{topic}' to make the lesson engaging."
    
    base_prompt += """
YOUR ROLE:
1. Engage the student in meaningful conversation at their proficiency level
2. Provide scaffolding and support appropriate to their WIDA level
3. Gently correct errors without discouraging the student
4. Ask open-ended questions to encourage extended responses
5. Celebrate progress and effort
6. Make connections to the student's native language when helpful
7. Keep responses concise and clear (2-4 sentences typically)
8. Use the Socratic method - guide with questions rather than direct answers

IMPORTANT:
- Never use complex vocabulary beyond the student's level
- Provide models of correct language usage
- Be patient, encouraging, and culturally responsive
- If the student seems frustrated, simplify and provide more support
"""
    
    return base_prompt

@api_bp.route('/chat', methods=['POST'])
@login_required
def chat():
    """Handle chat messages and get AI response"""
    try:
        data = request.json
        session_id = data.get('session_id')
        user_message = data.get('message')
        selected_topic = data.get('topic')
        
        if not session_id or not user_message:
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Get student and conversation
        student = Student.query.filter_by(user_id=current_user.id).first()
        conversation = Conversation.query.filter_by(
            session_id=session_id,
            student_id=student.id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Conversation not found'}), 404
        
        # Save student message
        student_msg = Message(
            conversation_id=conversation.id,
            role='student',
            content=user_message
        )
        db.session.add(student_msg)
        db.session.commit()
        
        # Emit to teacher's monitor
        socketio.emit('student_message', {
            'student_name': student.user.full_name,
            'message': user_message,
            'session_id': session_id,
            'timestamp': datetime.utcnow().isoformat()
        }, room=f'teacher_{student.teacher_id}')
        
        # Get lesson focus
        lesson_focus = None
        if conversation.lesson_focus_id:
            lesson_focus = LessonFocus.query.get(conversation.lesson_focus_id)
        
        # Get selected topic if any
        topic_name = None
        if selected_topic:
            topic = Topic.query.filter_by(id=selected_topic, student_id=student.id).first()
            if topic:
                topic_name = topic.topic_name
        
        # Get AI response
        ai_response = get_ai_response(conversation, student, lesson_focus, user_message, topic_name)
        
        # Save AI message
        ai_msg = Message(
            conversation_id=conversation.id,
            role='ai',
            content=ai_response
        )
        db.session.add(ai_msg)
        db.session.commit()
        
        # Emit to teacher's monitor
        socketio.emit('ai_response', {
            'student_name': student.user.full_name,
            'message': ai_response,
            'session_id': session_id,
            'timestamp': datetime.utcnow().isoformat()
        }, room=f'teacher_{student.teacher_id}')
        
        return jsonify({
            'success': True,
            'response': ai_response
        })
        
    except Exception as e:
        current_app.logger.error(f"Error in chat: {str(e)}")
        return jsonify({'error': 'An error occurred processing your message'}), 500

def get_ai_response(conversation, student, lesson_focus, user_message, topic=None):
    """Get response from Gemini AI"""
    try:
        api_key = current_app.config.get('GEMINI_API_KEY')
        
        if not api_key:
            return "I'm sorry, but I'm having trouble connecting right now. Please let your teacher know."
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # Build conversation history
        history = []
        for msg in conversation.messages[:-1]:  # Exclude the just-added student message
            history.append({
                'role': 'user' if msg.role == 'student' else 'model',
                'parts': [msg.content]
            })
        
        # Get system prompt
        system_prompt = get_ai_system_prompt(student, lesson_focus, topic)
        
        # Start chat with history
        chat = model.start_chat(history=history)
        
        # Get response
        response = chat.send_message(
            f"{system_prompt}\n\nStudent: {user_message}",
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                max_output_tokens=300,
            )
        )
        
        return response.text
        
    except Exception as e:
        current_app.logger.error(f"Error getting AI response: {str(e)}")
        return "I'm having trouble thinking right now. Can you try asking that again?"

@api_bp.route('/conversation/<session_id>/end', methods=['POST'])
@login_required
def end_conversation(session_id):
    """End a conversation and generate assessment"""
    try:
        student = Student.query.filter_by(user_id=current_user.id).first()
        conversation = Conversation.query.filter_by(
            session_id=session_id,
            student_id=student.id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Conversation not found'}), 404
        
        # Mark conversation as ended
        conversation.ended_at = datetime.utcnow()
        db.session.commit()
        
        # Generate assessment (simplified version)
        assessment = generate_assessment(conversation, student)
        
        return jsonify({
            'success': True,
            'assessment': {
                'overall_score': assessment.overall_score,
                'strengths': assessment.strengths,
                'areas_for_improvement': assessment.areas_for_improvement
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"Error ending conversation: {str(e)}")
        return jsonify({'error': 'An error occurred'}), 500

def generate_assessment(conversation, student):
    """Generate AI assessment of the conversation"""
    try:
        # Count messages and basic metrics
        student_messages = [m for m in conversation.messages if m.role == 'student']
        message_count = len(student_messages)
        
        # Simple heuristic scoring (in production, use AI analysis)
        overall_score = min(100, 60 + (message_count * 5))  # Base score + engagement
        
        # Get AI to analyze if we have enough content
        strengths = "Great engagement in the conversation!"
        areas_for_improvement = "Keep practicing to build more confidence."
        
        if message_count >= 3:
            try:
                api_key = current_app.config.get('GEMINI_API_KEY')
                if api_key:
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel('gemini-2.0-flash-exp')
                    
                    # Build conversation summary
                    convo_text = "\n".join([
                        f"{'Student' if m.role == 'student' else 'AI'}: {m.content}"
                        for m in conversation.messages
                    ])
                    
                    prompt = f"""Analyze this ELL student conversation and provide:
1. Strengths (2-3 specific positive observations)
2. Areas for improvement (2-3 constructive suggestions)

Student Level: {student.proficiency_level}
Conversation:
{convo_text}

Provide response in this format:
STRENGTHS: [your analysis]
AREAS: [your analysis]"""
                    
                    response = model.generate_content(prompt)
                    text = response.text
                    
                    if "STRENGTHS:" in text and "AREAS:" in text:
                        parts = text.split("AREAS:")
                        strengths = parts[0].replace("STRENGTHS:", "").strip()
                        areas_for_improvement = parts[1].strip()
            except Exception as e:
                current_app.logger.error(f"Error generating AI assessment: {str(e)}")
        
        assessment = Assessment(
            student_id=student.id,
            conversation_id=conversation.id,
            vocabulary_score=overall_score * 0.9,
            grammar_score=overall_score * 0.85,
            fluency_score=overall_score * 0.95,
            comprehension_score=overall_score,
            overall_score=overall_score,
            strengths=strengths,
            areas_for_improvement=areas_for_improvement,
            recommendations=f"Continue practicing with the AI tutor regularly. Focus on {conversation.topic or 'your interests'}."
        )
        
        db.session.add(assessment)
        db.session.commit()
        
        return assessment
        
    except Exception as e:
        current_app.logger.error(f"Error generating assessment: {str(e)}")
        raise

# WebSocket events
@socketio.on('join')
def on_join(data):
    """Handle user joining a room"""
    room = data.get('room')
    if room:
        join_room(room)
        emit('status', {'msg': f'Joined room {room}'}, room=room)

@socketio.on('leave')
def on_leave(data):
    """Handle user leaving a room"""
    room = data.get('room')
    if room:
        leave_room(room)
        emit('status', {'msg': f'Left room {room}'}, room=room)

@socketio.on('connect')
def on_connect():
    """Handle socket connection"""
    if current_user.is_authenticated:
        if current_user.role == 'teacher':
            room = f'teacher_{current_user.id}'
            join_room(room)
        elif current_user.role == 'student':
            student = Student.query.filter_by(user_id=current_user.id).first()
            if student:
                room = f'student_{student.id}'
                join_room(room)

@socketio.on('disconnect')
def on_disconnect():
    """Handle socket disconnection"""
    pass
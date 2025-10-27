"""
Core Conversation Engine

Handles AI conversations in a domain-agnostic way.
Uses module plugins to get domain-specific behavior.
"""

from typing import Optional, Dict, Any, List
import google.generativeai as genai
from flask import current_app

from core.base_module import registry
from core.models import Conversation, Message, Learner, LessonFocus


class ConversationEngine:
    """
    Domain-agnostic conversation engine.
    
    This class handles:
    - Message routing
    - AI API calls
    - History management
    - Module delegation
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize conversation engine.
        
        Args:
            api_key: Optional Gemini API key (defaults to app config)
        """
        self.api_key = api_key
    
    def send_message(
        self,
        conversation: Conversation,
        message: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Send a message and get AI response.
        
        Args:
            conversation: Conversation model instance
            message: User's message
            context: Optional context (e.g., selected topic)
            
        Returns:
            Dict with 'response', 'metadata', etc.
        """
        # Get the module for this conversation
        module = registry.get(conversation.module_id)
        if not module:
            return {
                'error': f"Module '{conversation.module_id}' not found",
                'response': "I'm sorry, but there was a configuration error."
            }
        
        # Get learner and lesson
        learner = Learner.query.get(conversation.learner_id)
        lesson = None
        if conversation.lesson_focus_id:
            lesson = LessonFocus.query.get(conversation.lesson_focus_id)
        
        # Let module pre-process the message
        processed = module.process_message(message, learner, lesson, context)
        
        # Generate system prompt using module
        system_prompt = module.generate_system_prompt(learner, lesson, context)
        
        # Build conversation history
        history = self._build_history(conversation)
        
        # Get AI response
        ai_response = self._call_ai(
            system_prompt,
            processed.get('message', message),
            history
        )
        
        # Let module post-process the response
        result = module.process_response(ai_response, learner, lesson, context)
        
        return result
    
    def _build_history(self, conversation: Conversation) -> List[Dict[str, Any]]:
        """
        Build conversation history for AI context.
        
        Args:
            conversation: Conversation model instance
            
        Returns:
            List of message dicts for AI API
        """
        history = []
        
        # Exclude the most recent message (it's the one we're responding to)
        for msg in conversation.messages[:-1]:
            history.append({
                'role': 'user' if msg.role == 'learner' else 'model',
                'parts': [msg.content]
            })
        
        return history
    
    def _call_ai(
        self,
        system_prompt: str,
        user_message: str,
        history: List[Dict[str, Any]]
    ) -> str:
        """
        Call the AI API (currently Google Gemini).
        
        Args:
            system_prompt: System instructions for AI behavior
            user_message: User's message
            history: Previous conversation history
            
        Returns:
            AI's response text
        """
        try:
            # Get API key
            api_key = self.api_key or current_app.config.get('GEMINI_API_KEY')
            
            if not api_key:
                return "I'm sorry, but I'm having trouble connecting right now. Please let your instructor know."
            
            # Configure Gemini
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.0-flash-exp')
            
            # Start chat with history
            chat = model.start_chat(history=history)
            
            # Get response
            response = chat.send_message(
                f"{system_prompt}\n\nUser: {user_message}",
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=300,
                )
            )
            
            return response.text
            
        except Exception as e:
            current_app.logger.error(f"Error calling AI: {str(e)}")
            return "I'm having trouble thinking right now. Can you try asking that again?"


class AssessmentEngine:
    """
    Domain-agnostic assessment engine.
    
    Uses module plugins to determine what to assess.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize assessment engine."""
        self.api_key = api_key
    
    def generate_assessment(
        self,
        conversation: Conversation,
        learner: Learner
    ) -> Dict[str, Any]:
        """
        Generate AI assessment of conversation.
        
        Args:
            conversation: Conversation model instance
            learner: Learner model instance
            
        Returns:
            Dict with assessment data
        """
        # Get the module
        module = registry.get(conversation.module_id)
        if not module:
            return self._default_assessment(conversation)
        
        # Get assessment criteria from module
        criteria = module.get_assessment_criteria()
        
        # Count messages for engagement score
        learner_messages = [m for m in conversation.messages if m.role == 'learner']
        message_count = len(learner_messages)
        
        # Base score on engagement
        overall_score = min(100, 60 + (message_count * 5))
        
        # If we have enough content, use AI for detailed assessment
        if message_count >= 3:
            ai_assessment = self._ai_analyze(conversation, learner, criteria)
            if ai_assessment:
                return ai_assessment
        
        # Fallback to simple assessment
        return {
            'overall_score': overall_score,
            'scores': {criterion: overall_score for criterion in criteria},
            'strengths': 'Great engagement in the conversation!',
            'areas_for_improvement': 'Keep practicing to build more confidence.',
            'recommendations': f'Continue practicing regularly. Focus on {conversation.topic or "your interests"}.'
        }
    
    def _ai_analyze(
        self,
        conversation: Conversation,
        learner: Learner,
        criteria: List[str]
    ) -> Optional[Dict[str, Any]]:
        """
        Use AI to analyze conversation and generate assessment.
        
        Args:
            conversation: Conversation instance
            learner: Learner instance
            criteria: List of assessment criteria
            
        Returns:
            Assessment dict or None if failed
        """
        try:
            api_key = self.api_key or current_app.config.get('GEMINI_API_KEY')
            if not api_key:
                return None
            
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.0-flash-exp')
            
            # Build conversation summary
            convo_text = "\n".join([
                f"{'Learner' if m.role == 'learner' else 'AI'}: {m.content}"
                for m in conversation.messages
            ])
            
            # Get module info for context
            module = registry.get(conversation.module_id)
            module_name = module.name if module else conversation.module_id
            
            prompt = f"""Analyze this {module_name} learning conversation and provide:

1. Strengths (2-3 specific positive observations)
2. Areas for improvement (2-3 constructive suggestions)
3. Score each of these criteria on a scale of 0-100:
   {', '.join(criteria)}

Conversation:
{convo_text}

Provide response in this format:
STRENGTHS: [your analysis]
AREAS: [your analysis]
SCORES: {', '.join([f'{c}=X' for c in criteria])}
"""
            
            response = model.generate_content(prompt)
            text = response.text
            
            # Parse response
            assessment = self._parse_assessment_response(text, criteria)
            return assessment
            
        except Exception as e:
            current_app.logger.error(f"Error generating AI assessment: {str(e)}")
            return None
    
    def _parse_assessment_response(
        self,
        text: str,
        criteria: List[str]
    ) -> Dict[str, Any]:
        """Parse AI assessment response."""
        result = {
            'strengths': '',
            'areas_for_improvement': '',
            'scores': {},
            'overall_score': 75.0
        }
        
        # Parse sections
        if "STRENGTHS:" in text:
            parts = text.split("AREAS:")
            result['strengths'] = parts[0].replace("STRENGTHS:", "").strip()
            
            if len(parts) > 1:
                remaining = parts[1]
                if "SCORES:" in remaining:
                    areas_part, scores_part = remaining.split("SCORES:")
                    result['areas_for_improvement'] = areas_part.strip()
                    
                    # Parse scores
                    for criterion in criteria:
                        for line in scores_part.split(','):
                            if criterion.lower() in line.lower():
                                try:
                                    score = float(''.join(filter(str.isdigit, line)))
                                    result['scores'][criterion] = score
                                except:
                                    result['scores'][criterion] = 75.0
        
        # Calculate overall score
        if result['scores']:
            result['overall_score'] = sum(result['scores'].values()) / len(result['scores'])
        
        return result
    
    def _default_assessment(self, conversation: Conversation) -> Dict[str, Any]:
        """Generate default assessment when module not found."""
        message_count = len([m for m in conversation.messages if m.role == 'learner'])
        overall_score = min(100, 60 + (message_count * 5))
        
        return {
            'overall_score': overall_score,
            'scores': {'engagement': overall_score},
            'strengths': 'Good participation!',
            'areas_for_improvement': 'Keep practicing!',
            'recommendations': 'Continue learning regularly.'
        }

"""
ELL Module - English Language Learning

This is a plugin module for the core tutoring system.
It provides ELL-specific prompts, assessment criteria, and behavior.
"""

from core.base_module import BaseModule
from typing import Dict, Any, List, Optional


class ELLModule(BaseModule):
    """English Language Learning module."""
    
    def __init__(self):
        super().__init__(
            module_id='ell',
            name='English Language Learning',
            version='1.0.0'
        )
    
    def get_learner_profile_fields(self) -> Dict[str, Any]:
        """
        ELL learners need:
        - grade_level: What grade they're in
        - native_language: Their first language
        - proficiency_level: WIDA proficiency level
        """
        from extensions import db
        
        return {
            'grade_level': db.Column(db.String(10)),
            'native_language': db.Column(db.String(50)),
            'proficiency_level': db.Column(db.String(50))  # WIDA 1-6
        }
    
    def get_lesson_fields(self) -> Dict[str, Any]:
        """
        ELL lessons need:
        - wida_domain: Speaking, Listening, Reading, Writing
        - wida_level: Level 1-6
        - skill_focus: Specific skill being worked on
        """
        from extensions import db
        
        return {
            'wida_domain': db.Column(db.String(50)),
            'wida_level': db.Column(db.String(50)),
            'skill_focus': db.Column(db.Text)
        }
    
    def generate_system_prompt(
        self,
        learner: Any,
        lesson: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate AI prompt for ELL tutoring.
        
        This is the heart of the ELL module - it tells the AI how to
        behave as an English language tutor.
        """
        # Get ELL-specific data from learner's module_data JSON
        ell_data = learner.module_data.get('ell', {})
        grade_level = ell_data.get('grade_level', 'Unknown')
        native_language = ell_data.get('native_language', 'Unknown')
        proficiency_level = ell_data.get('proficiency_level', 'Unknown')
        
        base_prompt = f"""You are an adaptive AI English tutor for English Language Learners (ELL students). 

STUDENT PROFILE:
- Name: {learner.user.full_name}
- Grade Level: {grade_level}
- Native Language: {native_language}
- Current Proficiency: {proficiency_level}
"""
        
        # Add lesson focus if provided
        if lesson and lesson.module_data:
            lesson_data = lesson.module_data.get('ell', {})
            if lesson_data:
                base_prompt += f"""
CURRENT LESSON FOCUS:
- WIDA Domain: {lesson_data.get('wida_domain', 'N/A')}
- WIDA Level: {lesson_data.get('wida_level', 'N/A')}
- Skill Focus: {lesson_data.get('skill_focus', 'N/A')}
- Lesson Topic: {lesson.title}
- Teacher Instructions: {lesson.instructions}
"""
        
        # Add topic context if provided
        if context and context.get('topic'):
            base_prompt += f"\nSTUDENT INTEREST: Incorporate the topic of '{context['topic']}' to make the lesson engaging."
        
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
    
    def get_assessment_criteria(self) -> List[str]:
        """
        ELL assessments focus on:
        - Vocabulary usage and range
        - Grammar accuracy
        - Fluency in expression
        - Comprehension of English
        """
        return ['vocabulary', 'grammar', 'fluency', 'comprehension']
    
    def get_blueprints(self) -> List[Any]:
        """
        Return ELL-specific Flask blueprints.
        
        For now, we'll use the core blueprints.
        In the future, this could return custom ELL routes.
        """
        return []
    
    def initialize(self, app: Any) -> None:
        """
        Initialize ELL module with the app.
        
        This is called once during startup.
        """
        app.logger.info(f"Initialized {self.name} v{self.version}")


# Convenience function to get learner's ELL data
def get_ell_data(learner) -> Dict[str, Any]:
    """
    Get ELL-specific data from a learner's profile.
    
    Args:
        learner: Learner model instance
        
    Returns:
        Dict with ELL-specific fields
    """
    return learner.module_data.get('ell', {})


# Convenience function to set learner's ELL data
def set_ell_data(learner, **kwargs) -> None:
    """
    Set ELL-specific data on a learner's profile.
    
    Args:
        learner: Learner model instance
        **kwargs: ELL-specific fields to set
        
    Example:
        set_ell_data(learner, 
                    grade_level='5',
                    native_language='Spanish',
                    proficiency_level='Developing')
    """
    if not learner.module_data:
        learner.module_data = {}
    
    if 'ell' not in learner.module_data:
        learner.module_data['ell'] = {}
    
    learner.module_data['ell'].update(kwargs)

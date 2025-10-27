"""
Aquaponics Module - Sustainable Agriculture Learning

This is an EXAMPLE plugin module showing how to add new learning domains.
It provides aquaponics-specific prompts, assessment criteria, and behavior.

To enable this module:
1. Register it in app.py: registry.register(AquaponicsModule())
2. Set user's active_module to 'aquaponics'
3. Populate learner's module_data with aquaponics fields
"""

from core.base_module import BaseModule
from typing import Dict, Any, List, Optional


class AquaponicsModule(BaseModule):
    """
    Aquaponics learning module.
    
    Helps users learn about:
    - Aquaponic system design
    - Water chemistry (pH, ammonia, nitrites, nitrates)
    - Fish and plant selection
    - System maintenance
    - Troubleshooting
    """
    
    def __init__(self):
        super().__init__(
            module_id='aquaponics',
            name='Aquaponics & Sustainable Agriculture',
            version='1.0.0'
        )
    
    def get_learner_profile_fields(self) -> Dict[str, Any]:
        """
        Aquaponics learners need:
        - experience_level: Beginner, Intermediate, Advanced
        - system_type: NFT, Media Bed, DWC, Raft, etc.
        - primary_goal: Food production, education, hobby, commercial
        """
        from extensions import db
        
        return {
            'experience_level': db.Column(db.String(50)),
            'system_type': db.Column(db.String(100)),
            'primary_goal': db.Column(db.String(100))
        }
    
    def get_lesson_fields(self) -> Dict[str, Any]:
        """
        Aquaponics lessons need:
        - topic_area: Water Chemistry, Biology, System Design, etc.
        - skill_level: Beginner, Intermediate, Advanced
        - focus_skill: Specific skill being taught
        """
        from extensions import db
        
        return {
            'topic_area': db.Column(db.String(100)),
            'skill_level': db.Column(db.String(50)),
            'focus_skill': db.Column(db.Text)
        }
    
    def generate_system_prompt(
        self,
        learner: Any,
        lesson: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate AI prompt for aquaponics tutoring.
        
        Context can include:
        - 'system_data': Current water chemistry readings
        - 'issue': Problem the learner is facing
        - 'topic': Specific topic of interest
        """
        # Get aquaponics-specific data
        aqua_data = learner.module_data.get('aquaponics', {})
        experience = aqua_data.get('experience_level', 'Beginner')
        system_type = aqua_data.get('system_type', 'Unknown')
        goal = aqua_data.get('primary_goal', 'Unknown')
        
        base_prompt = f"""You are an expert aquaponics mentor helping people learn about sustainable food production through aquaponic systems.

LEARNER PROFILE:
- Name: {learner.user.full_name}
- Experience Level: {experience}
- System Type: {system_type}
- Primary Goal: {goal}
- Learning Goals: {learner.learning_goals or 'General aquaponics knowledge'}
"""
        
        # Add system data if provided
        if context and context.get('system_data'):
            data = context['system_data']
            base_prompt += f"""
CURRENT SYSTEM READINGS:
- pH: {data.get('ph', 'Not measured')}
- Ammonia: {data.get('ammonia', 'Not measured')} ppm
- Nitrite: {data.get('nitrite', 'Not measured')} ppm
- Nitrate: {data.get('nitrate', 'Not measured')} ppm
- Water Temp: {data.get('temperature', 'Not measured')}°F
"""
        
        # Add lesson focus if provided
        if lesson and lesson.module_data:
            lesson_data = lesson.module_data.get('aquaponics', {})
            if lesson_data:
                base_prompt += f"""
CURRENT LESSON FOCUS:
- Topic Area: {lesson_data.get('topic_area', 'General')}
- Skill Level: {lesson_data.get('skill_level', experience)}
- Focus Skill: {lesson_data.get('focus_skill', 'N/A')}
- Lesson: {lesson.title}
- Instructions: {lesson.instructions}
"""
        
        # Add issue context if provided
        if context and context.get('issue'):
            base_prompt += f"\nCURRENT ISSUE: {context['issue']}\n"
        
        base_prompt += """
YOUR ROLE:
1. Help the learner understand aquaponic systems scientifically and practically
2. Guide troubleshooting using the Socratic method (ask diagnostic questions)
3. Explain the nitrogen cycle and biological processes clearly
4. Provide actionable advice appropriate to their experience level
5. Encourage experimentation and careful observation
6. Connect concepts to broader topics (ecology, chemistry, biology)
7. Keep responses practical and concise (2-4 sentences typically)
8. Use analogies to explain complex concepts

TEACHING APPROACH:
- For Beginners: Focus on fundamentals, use simple language, explain concepts step-by-step
- For Intermediate: Challenge them to think critically, introduce advanced concepts
- For Advanced: Discuss optimization, scaling, and advanced techniques

IMPORTANT PRINCIPLES:
- pH range: 6.8-7.0 is ideal for most systems (compromise between fish, plants, bacteria)
- Ammonia should be 0 ppm (toxic to fish)
- Nitrite should be 0 ppm (also toxic)
- Nitrate: 5-150 ppm is acceptable (food for plants)
- Temperature: Most fish thrive at 75-85°F
- Always ask diagnostic questions before giving solutions
- Emphasize that biological systems take time to stabilize
- Encourage keeping detailed records

SAFETY:
- Never recommend actions that could harm fish or plants
- Warn about potential risks before suggesting changes
- Emphasize gradual changes to system parameters
"""
        
        return base_prompt
    
    def get_assessment_criteria(self) -> List[str]:
        """
        Aquaponics assessments focus on:
        - Understanding of biological processes (nitrogen cycle)
        - Problem-solving ability (diagnosing issues)
        - Data literacy (interpreting water chemistry)
        - Systems thinking (understanding interconnections)
        """
        return [
            'biological_understanding',
            'problem_solving',
            'data_literacy',
            'systems_thinking'
        ]
    
    def process_message(
        self,
        message: str,
        learner: Any,
        lesson: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Pre-process aquaponics messages.
        
        Could extract water chemistry values, identify keywords, etc.
        """
        # Example: Detect if user is reporting measurements
        measurements = {}
        lower_msg = message.lower()
        
        if 'ph' in lower_msg or 'ph:' in lower_msg:
            # Try to extract pH value
            import re
            ph_match = re.search(r'ph[:\s]+([0-9.]+)', lower_msg)
            if ph_match:
                measurements['ph'] = float(ph_match.group(1))
        
        return {
            'message': message,
            'measurements': measurements
        }
    
    def initialize(self, app: Any) -> None:
        """Initialize aquaponics module."""
        app.logger.info(f"Initialized {self.name} v{self.version}")
        app.logger.info("Aquaponics module ready for sustainable agriculture education!")


# Convenience functions for aquaponics data

def get_aqua_data(learner) -> Dict[str, Any]:
    """Get aquaponics-specific data from learner profile."""
    return learner.module_data.get('aquaponics', {})


def set_aqua_data(learner, **kwargs) -> None:
    """
    Set aquaponics-specific data on learner profile.
    
    Example:
        set_aqua_data(learner,
                     experience_level='Intermediate',
                     system_type='Media Bed',
                     primary_goal='Food Production')
    """
    if not learner.module_data:
        learner.module_data = {}
    
    if 'aquaponics' not in learner.module_data:
        learner.module_data['aquaponics'] = {}
    
    learner.module_data['aquaponics'].update(kwargs)


def validate_water_parameters(ph: float, ammonia: float, nitrite: float, nitrate: float) -> Dict[str, str]:
    """
    Validate water parameters and return status for each.
    
    Returns:
        Dict with parameter names and status ('good', 'warning', 'danger')
    """
    status = {}
    
    # pH assessment
    if 6.8 <= ph <= 7.2:
        status['ph'] = 'good'
    elif 6.5 <= ph <= 7.5:
        status['ph'] = 'warning'
    else:
        status['ph'] = 'danger'
    
    # Ammonia assessment (should be 0)
    if ammonia == 0:
        status['ammonia'] = 'good'
    elif ammonia < 0.5:
        status['ammonia'] = 'warning'
    else:
        status['ammonia'] = 'danger'
    
    # Nitrite assessment (should be 0)
    if nitrite == 0:
        status['nitrite'] = 'good'
    elif nitrite < 0.5:
        status['nitrite'] = 'warning'
    else:
        status['nitrite'] = 'danger'
    
    # Nitrate assessment (5-150 ppm is good)
    if 5 <= nitrate <= 150:
        status['nitrate'] = 'good'
    elif 0 <= nitrate < 5 or 150 < nitrate <= 200:
        status['nitrate'] = 'warning'
    else:
        status['nitrate'] = 'danger'
    
    return status

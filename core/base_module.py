"""
Core Module System - Base Module Interface

This defines the interface that all content modules must implement.
Each domain (ELL, Aquaponics, STEM, etc.) creates a subclass of BaseModule.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class BaseModule(ABC):
    """
    Base class for all content modules.
    
    A module represents a specific domain of learning (ELL, Aquaponics, etc.)
    and provides the domain-specific logic, prompts, and models.
    """
    
    def __init__(self, module_id: str, name: str, version: str):
        """
        Initialize a content module.
        
        Args:
            module_id: Unique identifier (e.g., 'ell', 'aquaponics')
            name: Display name (e.g., 'English Language Learning')
            version: Semantic version (e.g., '1.0.0')
        """
        self.module_id = module_id
        self.name = name
        self.version = version
    
    @abstractmethod
    def get_learner_profile_fields(self) -> Dict[str, Any]:
        """
        Define additional fields needed for learner profiles in this domain.
        
        Returns:
            Dict mapping field names to their SQLAlchemy column definitions
            
        Example:
            {
                'proficiency_level': db.Column(db.String(50)),
                'native_language': db.Column(db.String(50))
            }
        """
        pass
    
    @abstractmethod
    def get_lesson_fields(self) -> Dict[str, Any]:
        """
        Define fields needed for lessons in this domain.
        
        Returns:
            Dict mapping field names to their SQLAlchemy column definitions
            
        Example:
            {
                'wida_level': db.Column(db.String(50)),
                'skill_focus': db.Column(db.Text)
            }
        """
        pass
    
    @abstractmethod
    def generate_system_prompt(
        self, 
        learner: Any,
        lesson: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate the AI system prompt for this domain.
        
        This is the core of the module - it tells the AI how to behave
        for this specific domain.
        
        Args:
            learner: The learner model instance
            lesson: Optional current lesson/focus
            context: Optional additional context (e.g., selected topic)
            
        Returns:
            Complete system prompt string for the AI
        """
        pass
    
    @abstractmethod
    def get_assessment_criteria(self) -> List[str]:
        """
        Define what aspects should be assessed in this domain.
        
        Returns:
            List of assessment criterion names
            
        Example:
            ['vocabulary', 'grammar', 'fluency', 'comprehension']
        """
        pass
    
    def get_blueprints(self) -> List[Any]:
        """
        Return Flask blueprints for this module's routes.
        
        Returns:
            List of Flask Blueprint objects
            
        Note: Optional - only implement if you need custom routes
        """
        return []
    
    def get_template_folder(self) -> Optional[str]:
        """
        Return path to module's template folder.
        
        Returns:
            Path to templates directory or None
        """
        return None
    
    def initialize(self, app: Any) -> None:
        """
        Initialize the module with the Flask app.
        
        This is called once during app startup. Use it for:
        - Registering blueprints
        - Setting up database tables
        - Loading configuration
        
        Args:
            app: Flask application instance
        """
        pass
    
    def process_message(
        self,
        message: str,
        learner: Any,
        lesson: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a message before sending to AI (optional pre-processing).
        
        Args:
            message: User's message
            learner: Learner model instance
            lesson: Optional lesson
            context: Optional context
            
        Returns:
            Dict with processed data (can include 'message', 'metadata', etc.)
        """
        return {'message': message}
    
    def process_response(
        self,
        response: str,
        learner: Any,
        lesson: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process AI response before sending to user (optional post-processing).
        
        Args:
            response: AI's response
            learner: Learner model instance
            lesson: Optional lesson
            context: Optional context
            
        Returns:
            Dict with processed data (can include 'response', 'metadata', etc.)
        """
        return {'response': response}
    
    def __repr__(self):
        return f"<Module {self.name} v{self.version}>"


class ModuleRegistry:
    """
    Registry for managing content modules.
    
    This is a singleton that tracks all available modules and allows
    the core system to interact with them.
    """
    
    def __init__(self):
        self._modules: Dict[str, BaseModule] = {}
        self._default_module: Optional[str] = None
    
    def register(self, module: BaseModule) -> None:
        """
        Register a content module.
        
        Args:
            module: BaseModule instance to register
        """
        if module.module_id in self._modules:
            raise ValueError(f"Module '{module.module_id}' already registered")
        
        self._modules[module.module_id] = module
        
        # First registered module becomes default
        if self._default_module is None:
            self._default_module = module.module_id
    
    def get(self, module_id: str) -> Optional[BaseModule]:
        """
        Get a registered module by ID.
        
        Args:
            module_id: Unique module identifier
            
        Returns:
            BaseModule instance or None if not found
        """
        return self._modules.get(module_id)
    
    def get_default(self) -> Optional[BaseModule]:
        """Get the default module (first registered)."""
        if self._default_module:
            return self._modules.get(self._default_module)
        return None
    
    def set_default(self, module_id: str) -> None:
        """Set the default module."""
        if module_id not in self._modules:
            raise ValueError(f"Module '{module_id}' not registered")
        self._default_module = module_id
    
    def list_modules(self) -> List[BaseModule]:
        """List all registered modules."""
        return list(self._modules.values())
    
    def get_module_ids(self) -> List[str]:
        """Get list of all registered module IDs."""
        return list(self._modules.keys())


# Global module registry instance
registry = ModuleRegistry()

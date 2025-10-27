# Modular Architecture Guide 🧩

This document explains the modular design of ELL Tutor and how to extend it for new domains (aquaponics, STEM, etc.).

## 🎯 Design Philosophy

ELL Tutor is built with **separation of concerns** to enable:
- ✅ Easy addition of new content domains
- ✅ Reusable core components
- ✅ Domain-specific customization
- ✅ Clean, maintainable codebase

## 🏗️ Current Architecture

### Core Components (Domain-Agnostic)

These work with ANY content domain:

```
Core System/
├── Authentication (auth.py)
│   ├── User management
│   ├── Login/logout
│   └── Session handling
│
├── Conversation Engine (api.py)
│   ├── Message routing
│   ├── WebSocket communication
│   ├── Real-time monitoring
│   └── AI integration
│
├── Assessment System (models.py)
│   ├── Performance tracking
│   ├── Progress metrics
│   └── Feedback generation
│
└── User Roles (models.py)
    ├── Learner (Student)
    ├── Instructor (Teacher)
    └── Admin (future)
```

### Domain-Specific Components (ELL)

These are specific to English Language Learning:

```
ELL Domain/
├── Student Profile
│   ├── Native language
│   ├── Proficiency level (WIDA)
│   └── Grade level
│
├── Lesson Focus
│   ├── WIDA domain (speaking, writing, etc.)
│   ├── WIDA level (1-6)
│   └── Skill focus
│
├── AI Prompts
│   ├── ELL-specific scaffolding
│   ├── Language learning strategies
│   └── Error correction approach
│
└── Assessment Criteria
    ├── Vocabulary score
    ├── Grammar score
    ├── Fluency score
    └── Comprehension score
```

## 🌱 Example: Aquaponics Module

Here's how you would create an aquaponics tutoring module:

### Step 1: Define Domain Models

```python
# modules/aquaponics/models.py

from extensions import db
from datetime import datetime

class AquaponicsStudent(db.Model):
    """Extension of base Student for aquaponics learning"""
    __tablename__ = 'aquaponics_students'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'))
    
    # Domain-specific fields
    experience_level = db.Column(db.String(50))  # Beginner, Intermediate, Advanced
    system_type = db.Column(db.String(100))      # NFT, Media Bed, DWC, etc.
    learning_goals = db.Column(db.Text)
    
    # System tracking
    systems = db.relationship('SystemProfile', backref='student', cascade='all, delete-orphan')

class SystemProfile(db.Model):
    """Student's aquaponic system details"""
    __tablename__ = 'system_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('aquaponics_students.id'))
    
    # System specifications
    tank_volume = db.Column(db.Float)
    fish_species = db.Column(db.String(100))
    fish_count = db.Column(db.Integer)
    plant_types = db.Column(db.Text)  # JSON list
    
    # Current parameters
    ph_level = db.Column(db.Float)
    ammonia_level = db.Column(db.Float)
    nitrite_level = db.Column(db.Float)
    nitrate_level = db.Column(db.Float)
    
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)

class AquaponicsLesson(db.Model):
    """Lesson focus for aquaponics"""
    __tablename__ = 'aquaponics_lessons'
    
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'))
    
    # Lesson parameters
    topic = db.Column(db.String(200))  # "pH Management", "Fish Feeding", etc.
    skill_level = db.Column(db.String(50))
    focus_area = db.Column(db.Text)    # Water chemistry, biology, system design
    
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

### Step 2: Create Domain Prompts

```python
# modules/aquaponics/prompts.py

def get_aquaponics_system_prompt(student, system, lesson, issue=None):
    """Generate AI prompt for aquaponics guidance"""
    
    base_prompt = f"""You are an expert aquaponics mentor helping students learn about sustainable food production.

STUDENT PROFILE:
- Name: {student.user.full_name}
- Experience Level: {student.experience_level}
- Learning Goals: {student.learning_goals}

SYSTEM DETAILS:
- Tank Size: {system.tank_volume}L
- Fish: {system.fish_count} {system.fish_species}
- Plants: {system.plant_types}
- Current pH: {system.ph_level}
- Ammonia: {system.ammonia_level} ppm
- Nitrite: {system.nitrite_level} ppm
- Nitrate: {system.nitrate_level} ppm
"""
    
    if lesson:
        base_prompt += f"""
CURRENT LESSON:
- Topic: {lesson.topic}
- Skill Level: {lesson.skill_level}
- Focus: {lesson.focus_area}
"""
    
    if issue:
        base_prompt += f"\nCURRENT ISSUE: {issue}\n"
    
    base_prompt += """
YOUR ROLE:
1. Help the student understand aquaponic systems scientifically
2. Guide troubleshooting with the Socratic method (ask questions)
3. Explain the nitrogen cycle and biological processes
4. Provide actionable advice appropriate to their experience level
5. Encourage experimentation and observation
6. Connect to broader concepts (ecology, chemistry, biology)
7. Keep responses practical and concise (2-4 sentences)

IMPORTANT:
- Adjust technical complexity to their experience level
- Ask diagnostic questions before giving solutions
- Encourage critical thinking about cause and effect
- Emphasize patience (biological systems take time)
"""
    
    return base_prompt

def get_troubleshooting_prompt(system_data):
    """Generate prompt for system analysis"""
    return f"""Analyze this aquaponic system and identify potential issues:
    
pH: {system_data['ph']}
Ammonia: {system_data['ammonia']} ppm
Nitrite: {system_data['nitrite']} ppm
Nitrate: {system_data['nitrate']} ppm

Provide:
1. System health assessment
2. Potential problems
3. Suggested actions
"""
```

### Step 3: Create Module Blueprint

```python
# modules/aquaponics/blueprints.py

from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from .models import AquaponicsStudent, SystemProfile, AquaponicsLesson
from .prompts import get_aquaponics_system_prompt
import google.generativeai as genai

aquaponics_bp = Blueprint('aquaponics', __name__, url_prefix='/aquaponics')

@aquaponics_bp.route('/dashboard')
@login_required
def dashboard():
    """Aquaponics student dashboard"""
    student = AquaponicsStudent.query.filter_by(
        student_id=current_user.id
    ).first()
    
    if not student:
        # First time - set up profile
        return render_template('aquaponics/setup.html')
    
    systems = SystemProfile.query.filter_by(student_id=student.id).all()
    return render_template('aquaponics/dashboard.html', 
                          student=student, 
                          systems=systems)

@aquaponics_bp.route('/system/<int:system_id>/update', methods=['POST'])
@login_required
def update_system_parameters(system_id):
    """Update system water chemistry readings"""
    system = SystemProfile.query.get_or_404(system_id)
    
    # Update parameters from form
    system.ph_level = request.form.get('ph', type=float)
    system.ammonia_level = request.form.get('ammonia', type=float)
    system.nitrite_level = request.form.get('nitrite', type=float)
    system.nitrate_level = request.form.get('nitrate', type=float)
    
    db.session.commit()
    
    return jsonify({'success': True})

@aquaponics_bp.route('/troubleshoot', methods=['POST'])
@login_required
def troubleshoot():
    """Get AI help for system issues"""
    data = request.json
    system_id = data.get('system_id')
    issue_description = data.get('issue')
    
    system = SystemProfile.query.get_or_404(system_id)
    student = AquaponicsStudent.query.get(system.student_id)
    lesson = AquaponicsLesson.query.filter_by(is_active=True).first()
    
    # Get AI guidance
    prompt = get_aquaponics_system_prompt(student, system, lesson, issue_description)
    
    # Use Gemini for response
    genai.configure(api_key=current_app.config['GEMINI_API_KEY'])
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    response = model.generate_content(prompt)
    
    return jsonify({
        'success': True,
        'guidance': response.text
    })
```

### Step 4: Register Module in Main App

```python
# app.py

# Add to imports
from modules.aquaponics.blueprints import aquaponics_bp

# Add to blueprint registration
app.register_blueprint(aquaponics_bp)
```

### Step 5: Create Templates

```html
<!-- templates/aquaponics/dashboard.html -->

{% extends "base.html" %}

{% block content %}
<div class="aquaponics-dashboard">
    <h1>🌱 My Aquaponic Systems</h1>
    
    {% for system in systems %}
    <div class="system-card">
        <h3>{{ system.fish_species }} System</h3>
        
        <div class="parameters">
            <div class="param" data-status="{{ 'good' if 6.5 <= system.ph_level <= 7.5 else 'warning' }}">
                <span class="label">pH:</span>
                <span class="value">{{ system.ph_level }}</span>
            </div>
            
            <div class="param" data-status="{{ 'good' if system.ammonia_level < 0.5 else 'danger' }}">
                <span class="label">Ammonia:</span>
                <span class="value">{{ system.ammonia_level }} ppm</span>
            </div>
            
            <!-- More parameters... -->
        </div>
        
        <button onclick="updateParameters({{ system.id }})">
            Update Readings
        </button>
        
        <button onclick="getTroubleshootingHelp({{ system.id }})">
            Get AI Help
        </button>
    </div>
    {% endfor %}
</div>
{% endblock %}
```

## 🔌 Plugin Architecture (Future)

To make modules truly pluggable:

### 1. Module Registry

```python
# core/plugin_system.py

class ModuleRegistry:
    """Register and manage content modules"""
    
    def __init__(self):
        self.modules = {}
    
    def register(self, name, module):
        """Register a new content module"""
        self.modules[name] = module
    
    def get(self, name):
        """Get a registered module"""
        return self.modules.get(name)
    
    def list_modules(self):
        """List all available modules"""
        return list(self.modules.keys())

# Global registry
registry = ModuleRegistry()
```

### 2. Module Interface

```python
# core/base_module.py

class BaseModule:
    """Base class for all content modules"""
    
    def __init__(self, name, version):
        self.name = name
        self.version = version
    
    def get_student_model(self):
        """Return the student model for this domain"""
        raise NotImplementedError
    
    def get_lesson_model(self):
        """Return the lesson model for this domain"""
        raise NotImplementedError
    
    def get_system_prompt(self, student, lesson, context):
        """Generate AI prompt for this domain"""
        raise NotImplementedError
    
    def register_blueprints(self, app):
        """Register Flask blueprints"""
        raise NotImplementedError
    
    def get_assessment_criteria(self):
        """Return assessment criteria for this domain"""
        raise NotImplementedError
```

### 3. Module Implementation

```python
# modules/aquaponics/__init__.py

from core.base_module import BaseModule
from .models import AquaponicsStudent, AquaponicsLesson
from .prompts import get_aquaponics_system_prompt
from .blueprints import aquaponics_bp

class AquaponicsModule(BaseModule):
    """Aquaponics learning module"""
    
    def __init__(self):
        super().__init__('aquaponics', '1.0.0')
    
    def get_student_model(self):
        return AquaponicsStudent
    
    def get_lesson_model(self):
        return AquaponicsLesson
    
    def get_system_prompt(self, student, lesson, context):
        return get_aquaponics_system_prompt(
            student, 
            context.get('system'), 
            lesson,
            context.get('issue')
        )
    
    def register_blueprints(self, app):
        app.register_blueprint(aquaponics_bp)
    
    def get_assessment_criteria(self):
        return {
            'understanding': 'Comprehension of biological processes',
            'problem_solving': 'Ability to diagnose issues',
            'data_literacy': 'Interpretation of water chemistry',
            'systems_thinking': 'Understanding of interconnections'
        }

# Register the module
from core.plugin_system import registry
registry.register('aquaponics', AquaponicsModule())
```

## 📊 Data Flow

```
┌─────────────┐
│   Student   │
│   Inputs    │
└──────┬──────┘
       │
       v
┌─────────────────┐
│  Core Message   │
│     Router      │ ◄── Domain-agnostic
└──────┬──────────┘
       │
       v
┌─────────────────┐
│ Module Selector │
│ (based on user  │
│  profile/mode)  │
└──────┬──────────┘
       │
       ├─────────────┐
       v             v
┌───────────┐  ┌────────────┐
│    ELL    │  │ Aquaponics │ ◄── Domain-specific
│  Module   │  │   Module   │
└─────┬─────┘  └──────┬─────┘
      │               │
      v               v
┌─────────────────────────┐
│   Domain-Specific       │
│   System Prompt         │
└──────────┬──────────────┘
           │
           v
┌──────────────────────────┐
│      AI Engine           │
│  (Gemini/Claude/etc.)    │
└──────────┬───────────────┘
           │
           v
┌──────────────────────────┐
│    Format Response       │
│  (domain-appropriate)    │
└──────────┬───────────────┘
           │
           v
┌──────────────────────────┐
│   Update Database        │
│   Generate Assessment    │
└──────────┬───────────────┘
           │
           v
┌──────────────────────────┐
│   Return to Student      │
└──────────────────────────┘
```

## 🎯 Best Practices

### DO ✅
- Keep core components domain-agnostic
- Use composition over inheritance
- Make modules self-contained
- Document module interfaces
- Test modules independently
- Use clear naming conventions

### DON'T ❌
- Hardcode domain logic in core
- Create tight coupling between modules
- Duplicate core functionality
- Mix domain concerns
- Forget to document new modules

## 🚀 Creating Your First Module

1. **Choose your domain** (e.g., "robotics", "cooking", "art")
2. **Define domain models** (what data is unique to this domain?)
3. **Create AI prompts** (how should the AI behave for this domain?)
4. **Build blueprints** (what routes/views do you need?)
5. **Design templates** (what UI is specific to this domain?)
6. **Register module** (integrate with the main app)
7. **Test thoroughly** (ensure it works independently)
8. **Document** (help others understand and contribute)

## 📚 Module Ideas

- 🤖 **Robotics** - Help students build and program robots
- 👨‍🍳 **Cooking** - Recipe guidance and technique teaching
- 🎨 **Art** - Artistic techniques and critique
- 🧪 **Chemistry** - Lab guidance and experiment help
- 🌍 **Geography** - Interactive world exploration
- 🎵 **Music** - Theory and instrument learning
- 💰 **Finance** - Personal finance education
- 🏃 **Fitness** - Workout planning and form guidance

---

**The modular architecture makes it possible to create an entire ecosystem of AI-powered learning tools, all built on the same reliable core!** 🌟

# 🚀 Modular System Quick Start

Get up and running with the modular architecture in 5 minutes!

## ✨ What's Different?

**Old way (app.py):** Everything mixed together, hard to add new topics

**New way (app_modular.py):** Clean separation:
- **Core** = Universal tutoring system
- **Modules** = Topic-specific knowledge (ELL, Aquaponics, etc.)

## 📋 Quick Start (ELL Module)

### 1. Install & Setup (Same as before)

```bash
# Clone repo
git clone https://github.com/yourusername/ell-tutor.git
cd ell-tutor

# Install
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env: Add your GEMINI_API_KEY
```

### 2. Run Modular App

```bash
python app_modular.py
```

Visit http://localhost:5001

**It works exactly like before!** Same demo accounts, same features, but now it's modular.

### 3. Test It

- Login: `student_demo` / `student123`
- Start conversation
- AI acts as English tutor (ELL module)
- Everything works!

## 🌿 Quick Start (Aquaponics Module)

### 1. Enable Aquaponics

Edit `app_modular.py`:

```python
# Find these lines and UNCOMMENT them:

# Line ~15:
from modules.aquaponics.aquaponics_module import AquaponicsModule

# Line ~45 (inside create_app):
aqua_module = AquaponicsModule()
registry.register(aqua_module)
aqua_module.initialize(app)
```

### 2. Create Aquaponics User

Run Python shell:

```python
python
>>> from app_modular import create_app, db
>>> from core.models import User, Learner
>>> from modules.aquaponics.aquaponics_module import set_aqua_data
>>> from werkzeug.security import generate_password_hash
>>> 
>>> app = create_app()
>>> 
>>> with app.app_context():
...     # Create user
...     user = User(
...         username='farmer_demo',
...         email='farmer@demo.com',
...         password_hash=generate_password_hash('farmer123'),
...         role='learner',
...         full_name='Demo Farmer',
...         active_module='aquaponics'  # Important!
...     )
...     db.session.add(user)
...     db.session.flush()
...     
...     # Create learner profile
...     learner = Learner(
...         user_id=user.id,
...         learning_goals='Learn aquaponics system management'
...     )
...     db.session.add(learner)
...     db.session.flush()
...     
...     # Set aquaponics-specific data
...     set_aqua_data(
...         learner,
...         experience_level='Beginner',
...         system_type='Media Bed',
...         primary_goal='Food Production'
...     )
...     
...     db.session.commit()
...     print("✅ Aquaponics user created!")
```

### 3. Test Aquaponics Module

```bash
python app_modular.py
```

- Login: `farmer_demo` / `farmer123`
- Start conversation
- Ask: "My pH is 8.2, is that okay?"
- AI responds as aquaponics expert! 🌿

## 🎯 Module Comparison

### ELL Module

```python
# Student profile
{
    'ell': {
        'grade_level': '3',
        'native_language': 'Spanish',
        'proficiency_level': 'Developing'
    }
}

# AI prompt excerpt
"You are an English tutor. Student is at Developing level..."

# Assessment criteria
['vocabulary', 'grammar', 'fluency', 'comprehension']
```

### Aquaponics Module

```python
# Learner profile
{
    'aquaponics': {
        'experience_level': 'Beginner',
        'system_type': 'Media Bed',
        'primary_goal': 'Food Production'
    }
}

# AI prompt excerpt
"You are an aquaponics expert. Help with pH, nitrogen cycle..."

# Assessment criteria
['biological_understanding', 'problem_solving', 
 'data_literacy', 'systems_thinking']
```

## 📊 Architecture at a Glance

```
┌─────────────────────────────────────────┐
│            Your Application             │
└───────────┬─────────────────────────────┘
            │
            ├─→ Core System (universal)
            │   ├─ User management
            │   ├─ Conversations
            │   ├─ AI engine
            │   └─ Assessments
            │
            └─→ Modules (plug & play)
                ├─ ELL Module
                │  └─ English tutoring prompts
                │
                ├─ Aquaponics Module
                │  └─ Agricultural prompts
                │
                └─ Your Future Module
                   └─ Your domain prompts
```

## 🆕 Creating Your Own Module (5 Steps)

### Step 1: Create File

```bash
mkdir -p modules/cooking
touch modules/cooking/__init__.py
touch modules/cooking/cooking_module.py
```

### Step 2: Implement Interface

```python
# modules/cooking/cooking_module.py
from core.base_module import BaseModule

class CookingModule(BaseModule):
    def __init__(self):
        super().__init__(
            module_id='cooking',
            name='Cooking & Recipe Guidance',
            version='1.0.0'
        )
    
    def get_learner_profile_fields(self):
        from extensions import db
        return {
            'skill_level': db.Column(db.String(50)),
            'dietary_restrictions': db.Column(db.Text)
        }
    
    def get_lesson_fields(self):
        from extensions import db
        return {
            'cuisine_type': db.Column(db.String(100)),
            'technique_focus': db.Column(db.String(100))
        }
    
    def generate_system_prompt(self, learner, lesson, context):
        return """You are a professional chef teaching cooking.
        Help students learn techniques, recipes, and food science..."""
    
    def get_assessment_criteria(self):
        return ['technique', 'food_safety', 'creativity', 'timing']
```

### Step 3: Register Module

```python
# In app_modular.py
from modules.cooking.cooking_module import CookingModule

cooking = CookingModule()
registry.register(cooking)
cooking.initialize(app)
```

### Step 4: Create Users

```python
user.active_module = 'cooking'
learner.module_data = {
    'cooking': {
        'skill_level': 'Beginner',
        'dietary_restrictions': 'None'
    }
}
```

### Step 5: Test!

Start conversation → AI is now a cooking instructor! 👨‍🍳

## 🔍 Debugging

### Check Registered Modules

```python
from core.base_module import registry

print("Registered modules:")
for module in registry.list_modules():
    print(f"  - {module.name} ({module.module_id})")
```

### Check User's Module

```python
user = User.query.filter_by(username='student_demo').first()
print(f"Active module: {user.active_module}")
```

### Check Learner's Data

```python
learner = user.learner
print(f"Module data: {learner.module_data}")
```

### Test Module Directly

```python
from modules.ell.ell_module import ELLModule

ell = ELLModule()
prompt = ell.generate_system_prompt(learner, None, None)
print(prompt)
```

## 🆘 Troubleshooting

### "Module not found"
- Check module is registered in `app_modular.py`
- Check `registry.list_modules()` output

### "Wrong AI behavior"
- Check user's `active_module` field
- Check conversation's `module_id` field
- Make sure they match!

### "Missing fields"
- Check learner's `module_data` JSON
- Use module helper functions: `set_ell_data()`, `set_aqua_data()`

### "Can't import module"
- Check `__init__.py` exists in module folder
- Check module path is correct
- Restart Python if needed

## 📚 Learn More

- **Full Docs**: See `MODULAR_ARCHITECTURE.md`
- **Core Code**: Check `core/` folder
- **Examples**: Look at `modules/ell/` and `modules/aquaponics/`
- **Original Docs**: See `ARCHITECTURE.md` (older, but still useful)

## ✅ Checklist for July 2025

When you come back to work on aquaponics:

- [ ] Read this quick start again
- [ ] Read `MODULAR_ARCHITECTURE.md`
- [ ] Uncomment aquaponics module in `app_modular.py`
- [ ] Create test farmer user
- [ ] Test with water chemistry questions
- [ ] Add custom routes if needed
- [ ] Celebrate! 🎉

---

**You're all set!** The modular system is ready to grow with your projects. 🚀

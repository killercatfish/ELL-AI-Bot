# Contributing to ELL AI Tutor 🤝

Thank you for your interest in contributing! This project welcomes contributions from developers, educators, and learners of all skill levels.

## 🌟 Ways to Contribute

### 🐛 Report Bugs
Found a bug? [Open an issue](https://github.com/yourusername/ell-tutor/issues) with:
- Clear description of the problem
- Steps to reproduce
- Expected vs. actual behavior
- Screenshots (if applicable)
- Your environment (OS, Python version, browser)

### 💡 Suggest Features
Have an idea? We'd love to hear it! Open an issue with:
- Clear description of the feature
- Use case (why is it needed?)
- Proposed implementation (optional)
- Mockups or examples (optional)

### 📝 Improve Documentation
Documentation is crucial for open source. You can:
- Fix typos or unclear explanations
- Add examples or tutorials
- Translate documentation
- Create video guides

### 🧩 Add New Content Modules
Want to adapt this for a new domain (aquaponics, STEM, etc.)? See the **Modular Architecture** section below.

### 🎨 Improve UI/UX
- Submit design improvements
- Enhance accessibility
- Add mobile responsiveness
- Improve user workflows

## 🚀 Getting Started

### 1. Fork & Clone
```bash
# Fork the repository on GitHub, then:
git clone https://github.com/your-username/ell-tutor.git
cd ell-tutor
```

### 2. Set Up Development Environment
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Add your API keys to .env
```

### 3. Create a Branch
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/bug-description
```

### 4. Make Changes
- Write clean, readable code
- Follow existing code style
- Add comments for complex logic
- Update documentation if needed

### 5. Test Your Changes
```bash
# Run the application
python app.py

# Test in browser at http://localhost:5001
# Log in with demo accounts to test
```

### 6. Commit & Push
```bash
git add .
git commit -m "Description of your changes"
git push origin feature/your-feature-name
```

### 7. Open a Pull Request
- Go to the original repository
- Click "New Pull Request"
- Describe your changes clearly
- Link any related issues

## 📋 Code Guidelines

### Python Style
- Follow [PEP 8](https://pep8.org/) style guide
- Use meaningful variable names
- Add docstrings to functions
- Keep functions focused and small

### Example:
```python
def get_ai_system_prompt(student, lesson_focus, topic=None):
    """
    Generate system prompt for AI tutor.
    
    Args:
        student (Student): Student database model
        lesson_focus (LessonFocus): Current lesson focus or None
        topic (str): Optional student interest topic
        
    Returns:
        str: Formatted system prompt for AI
    """
    # Implementation...
```

### Commit Messages
Use clear, descriptive commit messages:
- ✅ `Add speech-to-text input for students`
- ✅ `Fix: Resolve WebSocket disconnection bug`
- ✅ `Docs: Add installation guide for Windows`
- ❌ `Update stuff`
- ❌ `Fix bug`

## 🧩 Adding New Content Modules

Want to create an aquaponics or STEM tutoring module? Here's the structure:

### 1. Create Module Directory
```
ell-tutor/
└── modules/
    └── aquaponics/         # Your new module
        ├── __init__.py
        ├── models.py       # Module-specific models
        ├── prompts.py      # AI prompts for this domain
        └── blueprints.py   # Routes for this module
```

### 2. Define Domain-Specific Models
```python
# modules/aquaponics/models.py
from extensions import db

class AquaponicSystem(db.Model):
    """Student's aquaponic system configuration"""
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'))
    tank_size = db.Column(db.Float)
    fish_type = db.Column(db.String(100))
    plant_type = db.Column(db.String(100))
    # ...
```

### 3. Create Custom Prompts
```python
# modules/aquaponics/prompts.py
def get_aquaponics_prompt(system_config, issue):
    """Generate AI prompt for aquaponics guidance"""
    return f"""You are an aquaponics expert helping students...
    System: {system_config}
    Current issue: {issue}
    Provide guidance appropriate for their level...
    """
```

### 4. Register Your Module
```python
# app.py
from modules.aquaponics.blueprints import aquaponics_bp
app.register_blueprint(aquaponics_bp, url_prefix='/aquaponics')
```

## 🔒 Security Guidelines

**NEVER commit:**
- API keys or secrets
- Database files
- User data
- Personal information
- Passwords (even hashed)

**Always:**
- Use environment variables for secrets
- Check `.gitignore` before committing
- Review diffs before pushing
- Report security issues privately

## 🧪 Testing

Currently, testing is manual. We welcome contributions to add:
- Unit tests (pytest)
- Integration tests
- E2E tests (Selenium/Playwright)
- Test coverage reporting

## 📦 Pull Request Process

1. **Update Documentation** - If your changes affect usage
2. **Self-Review** - Check your own PR for issues
3. **Be Responsive** - Respond to feedback promptly
4. **Be Patient** - Maintainers are volunteers

### PR Review Criteria
- ✅ Code works and doesn't break existing features
- ✅ Follows project style and conventions
- ✅ Includes documentation updates
- ✅ No secrets or sensitive data
- ✅ Meaningful commit messages

## 🎯 Priority Areas

We especially welcome contributions in:
- 🔊 Speech-to-text integration
- 🌍 Multi-language support
- 📊 Enhanced analytics
- ♿ Accessibility improvements
- 📱 Mobile UI improvements
- 🧪 Test coverage

## 💬 Questions?

- **General questions**: [GitHub Discussions](https://github.com/yourusername/ell-tutor/discussions)
- **Bug reports**: [GitHub Issues](https://github.com/yourusername/ell-tutor/issues)
- **Security issues**: Email maintainer privately (see README)

## 📜 Code of Conduct

### Our Pledge
We are committed to providing a welcoming, inclusive environment for everyone.

### Our Standards
- ✅ Be respectful and constructive
- ✅ Welcome diverse perspectives
- ✅ Focus on what's best for the community
- ✅ Show empathy toward others
- ❌ No harassment or discrimination
- ❌ No trolling or insulting comments
- ❌ No political or off-topic discussions

### Enforcement
Violations can be reported to project maintainers. All complaints will be reviewed and investigated.

## 🙏 Recognition

Contributors will be:
- Listed in [CONTRIBUTORS.md](CONTRIBUTORS.md)
- Mentioned in release notes
- Celebrated in the community!

---

**Thank you for making education more accessible through open source!** 🎓✨

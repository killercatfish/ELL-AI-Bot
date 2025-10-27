# ELL AI Tutor 🌍📚

> An adaptive AI-powered tutoring platform for English Language Learners (ELL) that provides personalized, scaffolded learning experiences aligned with WIDA standards.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/flask-3.0.0-green.svg)](https://flask.palletsprojects.com/)

## 🎯 What Is This?

ELL AI Tutor is a Flask-based web application that connects English Language Learners with an AI tutor that adapts to their proficiency level, native language, and interests. Teachers can monitor conversations in real-time and set lesson focuses aligned with WIDA standards.

**Key Features:**
- 🤖 **Adaptive AI Conversations** - AI adjusts language complexity based on student proficiency
- 👨‍🏫 **Teacher Dashboard** - Real-time monitoring and lesson focus setting
- 📊 **Automated Assessments** - AI-generated feedback on vocabulary, grammar, fluency
- 🎨 **Interest-Based Learning** - Personalized topics (soccer, animals, video games, etc.)
- 📱 **Real-Time Updates** - WebSocket-powered live conversation monitoring
- 🌐 **WIDA Standards Aligned** - Supports all 4 domains and proficiency levels

## 🏗️ Architecture

This project follows a **modular blueprint architecture** designed to be extensible beyond ELL education:

```
ell-tutor/
├── app.py                 # Application factory
├── models.py              # Database models
├── extensions.py          # Shared extensions (db, auth, socketio)
├── blueprints/            # Modular route handlers
│   ├── auth.py           # Authentication
│   ├── student.py        # Student interface
│   ├── teacher.py        # Teacher interface
│   └── api.py            # AI chat & WebSocket events
└── templates/             # Jinja2 HTML templates
```

### 🧩 Modular Design Philosophy

The core architecture separates:
- **Content-agnostic components** (auth, messaging, assessment engine)
- **Domain-specific logic** (ELL proficiency levels, WIDA standards)

This makes it straightforward to adapt the platform for:
- 🌿 Aquaponics education
- 🔬 STEM tutoring
- 🌍 Any topic-specific AI tutoring application

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip
- (Optional) Virtual environment tool

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/ell-tutor.git
cd ell-tutor
```

2. **Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your API keys:
# GEMINI_API_KEY=your-key-here
# SECRET_KEY=your-secret-key-here
```

5. **Run the application**
```bash
python app.py
```

The app will be available at `http://localhost:5001`

### 🎓 Demo Accounts

On first run, the app creates demo accounts:

**Teacher Account:**
- Username: `teacher_demo`
- Password: `teacher123`

**Student Account:**
- Username: `student_demo`
- Password: `student123`

## 🔧 Configuration

### Environment Variables

Create a `.env` file with:

```bash
# Required
GEMINI_API_KEY=your-google-gemini-api-key

# Optional (defaults provided)
SECRET_KEY=your-secret-key-for-sessions
DATABASE_URL=sqlite:///ell_tutor.db
FLASK_ENV=development
```

### Getting a Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file

## 📚 How It Works

### For Students
1. Log in with your credentials
2. Choose topics of interest (or use teacher-assigned topics)
3. Start a conversation with the AI tutor
4. The AI adapts to your proficiency level
5. Receive instant feedback and encouragement
6. View your progress and assessment history

### For Teachers
1. Set lesson focuses with WIDA alignment
2. Monitor student conversations in real-time
3. View detailed conversation histories
4. Access AI-generated assessments
5. Track student progress over time

### AI Integration

The system uses **Google Gemini** to:
- Generate contextually appropriate responses
- Adjust language complexity based on proficiency
- Provide scaffolding and error correction
- Generate post-conversation assessments
- Analyze vocabulary, grammar, and fluency

## 🗃️ Database Schema

**Core Models:**
- `User` - Base authentication (student/teacher roles)
- `Student` - ELL-specific profile (grade, native language, proficiency)
- `Teacher` - Teacher profile and school info
- `Conversation` - Chat sessions with metadata
- `Message` - Individual messages in conversations
- `Assessment` - AI-generated performance metrics
- `Topic` - Student interests for personalization
- `LessonFocus` - Teacher-set lesson parameters

## 🔮 Future Vision

This platform is designed to be **content-agnostic**. Future modules could include:

### 🌱 Aquaponics Module
- Plant/fish care guidance
- pH/nutrient monitoring advice
- System troubleshooting

### 🔬 STEM Learning Module
- Math problem-solving conversations
- Science concept exploration
- Engineering design guidance

### 🎨 Creative Arts Module
- Writing workshop feedback
- Art technique guidance
- Music theory tutoring

The core conversation engine, assessment system, and real-time monitoring can be reused across all domains.

## 🤝 Contributing

Contributions are welcome! This is an open-source educational project.

**Ways to contribute:**
- 🐛 Report bugs
- 💡 Suggest features
- 📝 Improve documentation
- 🧩 Add new content modules
- 🌍 Add language support
- 🎨 Improve UI/UX

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📋 Roadmap

- [ ] **Phase 1: Core Platform** ✅
  - [x] Student/teacher authentication
  - [x] AI conversation engine
  - [x] Real-time monitoring
  - [x] Basic assessments

- [ ] **Phase 2: Enhanced Features** (Current)
  - [ ] Speech-to-text input
  - [ ] Multi-language support
  - [ ] Advanced analytics dashboard
  - [ ] Export reports (PDF)

- [ ] **Phase 3: Modular Expansion**
  - [ ] Plugin architecture for new domains
  - [ ] Content marketplace
  - [ ] Community-contributed modules

- [ ] **Phase 4: Scale & Deploy**
  - [ ] Multi-tenant support
  - [ ] Cloud deployment guides
  - [ ] Mobile app (React Native)

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

This means:
- ✅ You can use it for any purpose (including commercial)
- ✅ You can modify and distribute it
- ✅ You can sublicense it
- ⚠️ You must include the original license
- ⚠️ No warranty provided

## 🙏 Acknowledgments

- Built with [Flask](https://flask.palletsprojects.com/)
- AI powered by [Google Gemini](https://ai.google.dev/)
- Inspired by WIDA English Language Development Standards
- Thanks to the open-source community

## 📞 Contact & Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/ell-tutor/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/ell-tutor/discussions)

---

**Note**: This project was initially developed for ELL education but is architected to support any domain-specific AI tutoring. The vision is to create a platform where educators can easily create AI-powered learning experiences for any subject matter.

Made with ❤️ for educators and learners everywhere.

#!/bin/bash
# ELL AI Tutor - Quick Setup Script
# For Unix/Mac systems

echo "🎓 ELL AI Tutor - Setup Script"
echo "================================"
echo ""

# Check Python version
echo "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✅ Found Python $PYTHON_VERSION"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✅ pip upgraded"
echo ""

# Install requirements
echo "Installing dependencies..."
pip install -r requirements.txt
if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cat > .env << EOL
# Google Gemini API Key
# Get your key from: https://makersuite.google.com/app/apikey
GEMINI_API_KEY=your_api_key_here

# Flask Secret Key (change this in production)
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
EOL
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your Gemini API key!"
    echo ""
else
    echo "✅ .env file already exists"
    echo ""
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p templates/auth templates/student templates/teacher
mkdir -p blueprints
echo "✅ Directories created"
echo ""

# Check if all files exist
echo "Checking project files..."
REQUIRED_FILES=("app.py" "models.py" "requirements.txt")
MISSING_FILES=()

for file in "${REQUIRED_FILES[@]}"; do
    if [ ! -f "$file" ]; then
        MISSING_FILES+=("$file")
    fi
done

if [ ${#MISSING_FILES[@]} -gt 0 ]; then
    echo "❌ Missing required files:"
    printf '   %s\n' "${MISSING_FILES[@]}"
    echo ""
    echo "Please ensure all project files are in the current directory."
    exit 1
else
    echo "✅ All required files present"
fi
echo ""

# Summary
echo "================================"
echo "✅ Setup Complete!"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your Gemini API key"
echo "   Get key from: https://makersuite.google.com/app/apikey"
echo ""
echo "2. Run the application:"
echo "   python app.py"
echo ""
echo "3. Open your browser to:"
echo "   http://localhost:5000"
echo ""
echo "Demo Accounts:"
echo "   Teacher: teacher_demo / teacher123"
echo "   Student: student_demo / student123"
echo ""
echo "Happy teaching! 🎓"
# GitHub Setup Guide 🚀

This guide will help you get your ELL Tutor project onto GitHub for the first time using Claude Desktop's GitHub integration.

## 📋 Prerequisites

- GitHub account (create at [github.com](https://github.com/signup))
- Claude Desktop installed with GitHub integration enabled
- The cleaned project files (you have these!)

## 🎯 Step-by-Step Setup

### Step 1: Download Your Cleaned Project

1. Download the entire `ell-tutor-github` folder from Claude
2. Save it somewhere on your computer (e.g., `~/Projects/ell-tutor-github`)
3. Verify you have these files:
   ```
   ell-tutor-github/
   ├── .gitignore
   ├── .env.example
   ├── LICENSE
   ├── README.md
   ├── CONTRIBUTING.md
   ├── CHANGELOG.md
   ├── requirements.txt
   ├── app.py
   ├── models.py
   ├── extensions.py
   ├── blueprints/
   └── templates/
   ```

### Step 2: Set Up API Keys

1. **Get a Gemini API Key:**
   - Go to [https://makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)
   - Click "Create API Key"
   - Copy the key

2. **Create your .env file:**
   ```bash
   # Copy the example file
   cp .env.example .env
   
   # Edit .env and add your keys
   # On Mac/Linux: nano .env
   # On Windows: notepad .env
   ```

3. **Add your keys to .env:**
   ```bash
   GEMINI_API_KEY=your-actual-key-here
   SECRET_KEY=generate-a-random-secret-here
   ```

4. **Generate a secret key:**
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
   Copy the output and use it as your `SECRET_KEY`

### Step 3: Test Locally (Recommended)

Before pushing to GitHub, make sure everything works:

```bash
# Navigate to your project
cd ~/Projects/ell-tutor-github

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

Visit `http://localhost:5001` and test with demo accounts:
- Teacher: `teacher_demo` / `teacher123`
- Student: `student_demo` / `student123`

If everything works, continue to GitHub setup!

### Step 4: Create GitHub Repository

1. Go to [github.com](https://github.com) and log in
2. Click the **"+"** in the top right → **"New repository"**
3. Fill in the details:
   - **Repository name**: `ell-tutor` (or your preferred name)
   - **Description**: "Adaptive AI tutoring platform for English Language Learners"
   - **Visibility**: 
     - Choose **Public** for open source
     - Or **Private** if you want to keep it private initially
   - **⚠️ DO NOT initialize with README, .gitignore, or license** (we have these!)
4. Click **"Create repository"**
5. **Copy the repository URL** (e.g., `https://github.com/yourusername/ell-tutor.git`)

### Step 5: Using Claude Desktop GitHub Integration

**Option A: Use Claude Desktop to Push (Recommended)**

1. Open Claude Desktop
2. Navigate to your project folder in the conversation
3. Say: "Please help me commit this project to GitHub at [your-repo-url]"
4. Claude Desktop will:
   - Initialize git
   - Add all files
   - Make the first commit
   - Push to your repository

**Option B: Manual Git Commands**

If you prefer to do it manually:

```bash
# Navigate to your project
cd ~/Projects/ell-tutor-github

# Initialize git repository
git init

# Add all files
git add .

# Make first commit
git commit -m "Initial commit: ELL AI Tutor platform

- Add Flask application with blueprint architecture
- Add AI conversation engine with Gemini integration
- Add teacher/student authentication
- Add real-time monitoring via WebSocket
- Add comprehensive documentation
- Add MIT License"

# Add remote repository (replace with your URL!)
git remote add origin https://github.com/yourusername/ell-tutor.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Step 6: Verify on GitHub

1. Go to your repository URL
2. You should see:
   - ✅ All your files
   - ✅ Properly formatted README
   - ✅ License badge
   - ✅ Professional structure
3. Click on README.md to see if it renders properly

### Step 7: Customize Your Repository

1. **Update README.md:**
   - Replace `yourusername` with your GitHub username
   - Add your name to the LICENSE file
   - Update contact information

2. **Add topics (tags):**
   - Go to repository settings
   - Add topics: `education`, `ai`, `flask`, `ell`, `tutoring`, `english-learning`

3. **Set up GitHub Pages (optional):**
   - Settings → Pages
   - Deploy documentation site

4. **Enable Discussions (optional):**
   - Settings → Features → Enable Discussions

### Step 8: Protect Your Secrets

**⚠️ CRITICAL: Make absolutely sure you didn't commit secrets!**

```bash
# Search for potential secrets in git history
git log --all --full-history --source --branches --remotes --tags -- .env

# If found, you need to remove them from history
# Use: git filter-repo or BFG Repo-Cleaner
```

If you accidentally committed secrets:
1. **Immediately revoke/regenerate the API key**
2. Remove the secret from git history
3. Force push the clean history

## 📝 Regular Git Workflow

After initial setup, use this workflow:

```bash
# Make changes to your code

# Check what changed
git status

# Add changed files
git add .

# Commit with meaningful message
git commit -m "Add speech-to-text feature for students"

# Push to GitHub
git push
```

## 🔄 Keeping Project Updated

As you work on the project in different sessions:

```bash
# Pull latest changes (if working from multiple computers)
git pull

# Make changes, test locally

# Stage changes
git add .

# Commit
git commit -m "Descriptive message"

# Push
git push
```

## 🌿 Branching Strategy

For larger features:

```bash
# Create a feature branch
git checkout -b feature/speech-to-text

# Make changes, commit regularly

# When ready, push branch
git push -u origin feature/speech-to-text

# Create Pull Request on GitHub
# After merge, delete branch
git checkout main
git pull
git branch -d feature/speech-to-text
```

## 🎯 Next Steps

Now that your project is on GitHub:

1. ✅ **Share it!** Send the link to collaborators
2. ✅ **Keep committing** - Regular small commits are better than large infrequent ones
3. ✅ **Accept contributions** - Review and merge pull requests
4. ✅ **Track issues** - Use GitHub Issues for bugs and features
5. ✅ **Celebrate!** You're now an open source contributor! 🎉

## 🆘 Troubleshooting

### "fatal: remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/yourusername/ell-tutor.git
```

### "Your branch is behind 'origin/main'"
```bash
git pull origin main
```

### "Permission denied (publickey)"
- Use HTTPS URL instead of SSH
- Or set up SSH keys: [GitHub SSH Guide](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)

### Accidentally committed secrets
1. Revoke the API key immediately
2. Use `git filter-repo` or BFG Repo-Cleaner
3. Force push: `git push --force`
4. Consider the repo compromised if it was public

## 📚 Resources

- [GitHub Documentation](https://docs.github.com/)
- [Git Cheat Sheet](https://education.github.com/git-cheat-sheet-education.pdf)
- [How to Write Good Commit Messages](https://chris.beams.io/posts/git-commit/)
- [Open Source Guides](https://opensource.guide/)

---

**You're all set!** Your project is now on GitHub and ready for collaboration. Remember to commit regularly and keep documentation updated as your project evolves.

Happy coding! 🚀

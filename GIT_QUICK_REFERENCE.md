# Git Quick Reference Card 🚀

A cheat sheet for common Git commands you'll use with this project.

## 📥 First Time Setup

```bash
# Clone your repository
git clone https://github.com/yourusername/ell-tutor.git
cd ell-tutor

# Configure your identity (first time only)
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

## 🔄 Daily Workflow

### Check Status
```bash
# See what changed
git status

# See differences in detail
git diff
```

### Stage & Commit Changes
```bash
# Stage all changes
git add .

# Stage specific file
git add app.py

# Commit with message
git commit -m "Add feature X"

# Stage and commit in one step (only for modified files)
git commit -am "Update feature Y"
```

### Push to GitHub
```bash
# Push to main branch
git push

# First push of new branch
git push -u origin branch-name
```

### Pull Latest Changes
```bash
# Get latest from GitHub
git pull

# Pull specific branch
git pull origin main
```

## 🌿 Branching

### Create & Switch Branches
```bash
# Create new branch
git branch feature-name

# Switch to branch
git checkout feature-name

# Create and switch in one command
git checkout -b feature-name

# See all branches
git branch -a
```

### Merge Branches
```bash
# Switch to main
git checkout main

# Merge feature branch
git merge feature-name

# Delete branch after merge
git branch -d feature-name
```

## ⏮️ Undo Changes

### Before Committing
```bash
# Discard changes to file
git checkout -- filename.py

# Unstage file (keep changes)
git reset HEAD filename.py

# Discard all local changes
git reset --hard HEAD
```

### After Committing
```bash
# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (discard changes)
git reset --hard HEAD~1

# Amend last commit message
git commit --amend -m "New message"
```

## 📜 History

```bash
# View commit history
git log

# One-line format
git log --oneline

# Show changes in commits
git log -p

# Show specific number of commits
git log -5

# Graphical view
git log --graph --oneline --all
```

## 🏷️ Tags (Versions)

```bash
# Create tag
git tag v1.0.0

# Create annotated tag
git tag -a v1.0.0 -m "Version 1.0.0"

# Push tags to GitHub
git push --tags

# List tags
git tag
```

## 🔍 Search

```bash
# Search for text in files
git grep "search term"

# Search in commit messages
git log --grep="search term"
```

## 🆘 Common Problems

### Merge Conflicts
```bash
# See conflicted files
git status

# After fixing conflicts manually:
git add fixed-file.py
git commit -m "Resolve merge conflicts"
```

### Accidentally Committed Secrets
```bash
# Remove from last commit
git reset HEAD~1
# Remove file from staging
git rm --cached .env
# Add to .gitignore
echo ".env" >> .gitignore
# Commit again
git add .gitignore
git commit -m "Remove .env from tracking"
```

### Wrong Branch
```bash
# Move uncommitted changes to new branch
git stash
git checkout -b correct-branch
git stash pop
```

### Need to Update .gitignore
```bash
# After adding to .gitignore, remove from git:
git rm -r --cached .
git add .
git commit -m "Update .gitignore"
```

## 🎯 Best Practices

### Commit Messages
```
✅ Good:
- "Add speech-to-text input for students"
- "Fix: Resolve WebSocket disconnection on mobile"
- "Refactor: Extract AI prompts to separate module"
- "Docs: Update installation guide for Windows"

❌ Bad:
- "update"
- "fix bug"
- "changes"
- "asdfasdf"
```

### Commit Frequency
- Commit often (every logical change)
- Commits should be atomic (one thing at a time)
- Push at end of work session
- Pull before starting work

### Branch Naming
```
feature/speech-to-text
fix/websocket-mobile-bug
docs/windows-installation
refactor/ai-prompts
```

## 🚀 Advanced

### Stash (Temporary Save)
```bash
# Save changes temporarily
git stash

# List stashes
git stash list

# Apply most recent stash
git stash pop

# Apply specific stash
git stash apply stash@{1}

# Clear all stashes
git stash clear
```

### Rebase (Advanced)
```bash
# Rebase current branch onto main
git rebase main

# Interactive rebase last 3 commits
git rebase -i HEAD~3
```

### Cherry-Pick (Copy Commit)
```bash
# Copy specific commit to current branch
git cherry-pick <commit-hash>
```

## 📱 GitHub-Specific

### Pull Requests
```bash
# Push feature branch
git push -u origin feature-name

# Then go to GitHub and create PR
```

### Sync Fork
```bash
# Add upstream remote (original repo)
git remote add upstream https://github.com/original/repo.git

# Fetch upstream changes
git fetch upstream

# Merge into your main
git checkout main
git merge upstream/main
```

## 🔗 Useful Aliases

Add to `~/.gitconfig`:

```ini
[alias]
    st = status
    co = checkout
    br = branch
    ci = commit
    lg = log --oneline --graph --all
    last = log -1 HEAD
    unstage = reset HEAD --
```

Then use like: `git st`, `git lg`, etc.

## 📚 Learn More

- **Official Git Docs**: https://git-scm.com/doc
- **GitHub Guides**: https://guides.github.com
- **Interactive Tutorial**: https://learngitbranching.js.org
- **Git Book**: https://git-scm.com/book/en/v2

## 🆘 Emergency Commands

### "Oh no, I messed up everything!"
```bash
# See what you did
git reflog

# Go back to before the mess
git reset --hard HEAD@{5}  # Adjust number as needed
```

### "I need to start over"
```bash
# DANGER: This deletes EVERYTHING uncommitted
git reset --hard HEAD
git clean -fd
```

### "GitHub shows files I don't want"
```bash
# Remove from git but keep locally
git rm --cached filename

# Force push (CAREFUL!)
git push --force
```

---

**Remember:** Git is your safety net. Commit often, and you can always go back! 🎯

**Pro Tip:** Before any destructive operation, create a backup branch:
```bash
git branch backup-before-scary-thing
```

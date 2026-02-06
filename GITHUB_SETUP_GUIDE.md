# 🚀 GitHub & Streamlit Cloud Setup Guide

## Overview

Your Zen Samurai game is now ready for GitHub and Streamlit Cloud deployment!

## Step 1: Create GitHub Repository

### Option A: Using GitHub Web Interface

1. Go to https://github.com/new
2. Fill in repository details:
   - **Repository name:** `zen-samurai` (or your preferred name)
   - **Description:** High-Performance 120 FPS Fighting Game
   - **Visibility:** Public (recommended for Streamlit Cloud)
   - **Initialize with:** Leave unchecked (we already have git)
3. Click "Create repository"

### Option B: Using GitHub CLI

```bash
# Install GitHub CLI if needed
brew install gh

# Authenticate with GitHub
gh auth login

# Create repository
gh repo create zen-samurai \
  --public \
  --source=. \
  --description="High-Performance 120 FPS Fighting Game" \
  --push
```

## Step 2: Push to GitHub

```bash
cd /Users/Sebastian/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources

# Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/zen-samurai.git

# Rename branch if needed
git branch -M main

# Push to GitHub
git push -u origin main
```

**Expected output:**
```
Enumerating objects: 148, done.
Counting objects: 100% (148/148), done.
Delta compression using up to 8 threads
Compressing objects: 100% (120/120), done.
Writing objects: 100% (148/148), 2.50 MiB | 1.25 MiB/s, done.
Total 148 (delta 0), reused 0 (delta 0), pack-reused 0
To https://github.com/YOUR_USERNAME/zen-samurai.git
 * [new branch]      main -> main
Branch 'main' is set to track remote branch 'main' from 'origin'.
```

## Step 3: Deploy to Streamlit Cloud

### Prerequisites
- GitHub account with your zen-samurai repository pushed
- Streamlit Cloud account (sign up at https://streamlit.io/cloud)

### Deployment Steps

1. **Go to Streamlit Cloud**
   - Visit https://share.streamlit.io

2. **Sign in with GitHub**
   - Click "Sign in with GitHub"
   - Authorize Streamlit to access your repositories

3. **Deploy New App**
   - Click "New app"
   - Fill in deployment details:
     - **Repository:** `YOUR_USERNAME/zen-samurai`
     - **Branch:** `main`
     - **Main file path:** `game_launcher_web.py`

4. **Click Deploy**
   - Wait 2-3 minutes for deployment
   - Your app will be live at: `https://zen-samurai-game.streamlit.app`

### Custom Domain (Optional)

If you want a custom domain:
1. In Streamlit Cloud dashboard
2. Go to Settings
3. Add custom domain
4. Configure DNS CNAME record with your domain provider

## Step 4: Configure Streamlit Secrets (Optional)

For API keys or sensitive data:

1. In Streamlit Cloud dashboard
2. Go to Settings → Secrets
3. Add secrets in TOML format:

```toml
[secrets]
api_key = "your-api-key"
database_url = "your-database-url"
```

**In your code:**
```python
import streamlit as st
api_key = st.secrets["api_key"]
```

## Step 5: Monitor Deployment

### View Logs
```bash
# In Streamlit Cloud dashboard
# Click your app → Manage app → View logs
```

### Common Issues

**Issue:** "ModuleNotFoundError: No module named 'pygame'"
- **Solution:** Streamlit Cloud doesn't support display-based libraries like pygame
- Streamlit launcher still works for launching desktop version

**Issue:** "ImportError for groq"
- **Solution:** Ensure all dependencies are in `requirements.txt`
- Commit and push changes

**Issue:** App takes too long to load**
- **Solution:** Check logs in Streamlit Cloud dashboard
- Reduce startup initialization if possible

## File Structure for Cloud

```
zen-samurai/
├── game_launcher_web.py         # ← Main app file (Streamlit)
├── pygame_fighting_game.py      # ← Game engine
├── web_server.py                # ← Flask launcher
├── web_game_launcher.html       # ← HTML launcher
├── requirements.txt             # ← Dependencies
├── .streamlit/
│   └── config.toml             # ← Streamlit config
├── .gitignore                  # ← Git ignore
└── README.md                   # ← Documentation
```

## What Works on Streamlit Cloud

✅ **Full Web Launcher UI**
- Game information display
- Controls guide
- Performance details
- Documentation access

✅ **Desktop App Launcher**
- Opens pygame window on your local machine
- Works from Streamlit Cloud

❌ **Direct In-Browser Gameplay**
- Streamlit Cloud doesn't support pygame rendering
- Use Streamlit's "Open in browser" for best UX

## Local Development

### Run Locally Before Deploying

```bash
cd /Users/Sebastian/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources

# Install dependencies
pip install -r requirements.txt

# Run Streamlit app locally
streamlit run game_launcher_web.py

# Should open at http://localhost:8501
```

### Test Changes

```bash
# Make changes to game_launcher_web.py
# Streamlit hot-reloads automatically

# Or restart manually
# Ctrl+C in terminal, then:
streamlit run game_launcher_web.py
```

## Continuous Deployment

### Auto-Deploy on Push

Streamlit Cloud automatically deploys when you push to your repository!

```bash
# Make changes
git add .
git commit -m "Add new feature"
git push origin main

# Wait 2-3 minutes
# Your Streamlit Cloud app auto-updates!
```

### Disable Auto-Deploy

If you want to test locally first:
1. Streamlit Cloud dashboard
2. Select your app
3. Settings → Manage app → Auto-deploy toggle OFF
4. Deploy manually when ready

## GitHub Actions (Optional)

For automated testing and linting:

Create `.github/workflows/tests.yml`:

```yaml
name: Tests
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - run: pip install -r requirements.txt
      - run: python -m pytest tests/
```

## Troubleshooting

### Remote Not Set

```bash
git remote -v  # Check existing remotes

# If empty, add:
git remote add origin https://github.com/YOUR_USERNAME/zen-samurai.git
```

### Branch Mismatch

```bash
# Check current branch
git branch

# If not on main:
git checkout main
```

### Authentication Failed

```bash
# Generate personal access token at:
# https://github.com/settings/tokens

# Use token as password when pushing:
# Username: YOUR_USERNAME
# Password: ghp_xxxxxxxxxxxx
```

### Large Files

If git rejects your push:

```bash
# Check file sizes
find . -size +50M

# Remove large files or add to .gitignore
git rm --cached large_file.bin
echo "large_file.bin" >> .gitignore
git commit -m "Remove large file"
```

## Next Steps

1. ✅ Repository created on GitHub
2. ✅ Code pushed to GitHub
3. ✅ Deploy to Streamlit Cloud
4. 📊 Share your game: `https://zen-samurai-game.streamlit.app`
5. 🎮 Play the game locally via the web launcher
6. 📈 Monitor performance and gather feedback

## Support

- **GitHub Issues:** https://github.com/YOUR_USERNAME/zen-samurai/issues
- **Streamlit Docs:** https://docs.streamlit.io/
- **Streamlit Cloud Docs:** https://docs.streamlit.io/streamlit-cloud/get-started

---

**Your game is ready for the world!** 🌍🎮


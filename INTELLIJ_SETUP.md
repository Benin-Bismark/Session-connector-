# IntelliJ IDEA Setup Guide for Session Connector

This guide walks you through setting up the Session Connector project in IntelliJ IDEA and pushing it to GitHub.

## Prerequisites

- IntelliJ IDEA (Community or Ultimate) 2023.1+
- Python 3.8+ installed
- Git installed and configured
- GitHub account

## Step 1: Open Project in IntelliJ

### Option A: From Welcome Screen
1. Open IntelliJ IDEA
2. Click **"Open"** or **"File" → "Open..."**
3. Navigate to the project directory: `C:\Users\VICTUS 16\session-connector`
4. Click **"OK"** / **"Open"**

### Option B: From Terminal
```bash
# Windows (if idea is in PATH)
idea C:\Users\VICTUS 16\session-connector
```

## Step 2: Configure Python SDK

1. **File → Project Structure** (Ctrl+Alt+Shift+S)
2. Under **Project Settings → Project**:
   - **SDK**: Select your Python 3.8+ interpreter
   - If not listed: Click **"Add SDK" → "Python SDK" → "System Interpreter"** and select python executable
3. Click **Apply → OK**

## Step 3: Enable Python Plugin (if not already)

1. **File → Settings → Plugins** (Ctrl+Alt+S)
2. Search for **"Python"** 
3. Ensure **Python Community Edition** is installed and enabled
4. Restart IntelliJ if prompted

## Step 4: Set Up Run Configuration

1. **Run → Edit Configurations...** (Alt+Shift+F10 → Edit Configurations)
2. Click **"+" → Python**
3. Configure:
   - **Name**: `Session Connector`
   - **Script path**: `C:\Users\VICTUS 16\session-connector\session_connector.py`
   - **Parameters**: `--init --memory-dir /tmp/test-memory` (for testing)
   - **Working directory**: `C:\Users\VICTUS 16\session-connector`
   - **Python interpreter**: Select your configured SDK
4. Click **Apply → OK**

## Step 5: Initialize Git Repository

### If not already a Git repo:
1. **VCS → Enable Version Control Integration...**
2. Select **Git** → **OK**

### If already initialized:
1. **Git → Remotes...** (or **VCS → Git → Remotes...**)
2. Click **"+"** to add remote:
   - **Name**: `origin`
   - **URL**: `https://github.com/Benin-Bismark/Session-connector-.git`
3. Click **OK**

## Step 6: Configure Git Settings

1. **File → Settings → Version Control → Git**
   - Ensure **Path to Git executable** is correct
   - Check **"Use credential helper"** for authentication
2. **File → Settings → Version Control → GitHub**
   - Click **"+"** → **Log in via Token**
   - Generate token at: https://github.com/settings/tokens
   - Add token with `repo` scope

## Step 7: Create Initial Commit

1. **Git → Commit...** (Ctrl+K)
2. In Commit tool window:
   - Review changes (all project files should be listed)
   - Write commit message: `feat: initial commit - Session Connector cross-session memory system`
   - Click **Commit** or **Commit and Push...**

### If using Commit and Push:
1. In Push dialog, verify remote `origin` and branch `main`
2. Click **Push**

## Step 8: Push to GitHub (if not done in Step 7)

1. **Git → Push...** (Ctrl+Shift+K)
2. Verify:
   - **Remote**: `origin`
   - **Branch**: `main` → `main`
3. Click **Push**
4. If prompted for credentials, use your GitHub token

## Step 9: Verify on GitHub

1. Open https://github.com/Benin-Bismark/Session-connector-.git
2. Verify all files are present:
   - `session_connector.py` (main script)
   - `README.md` (documentation)
   - `requirements.txt` (dependencies)
   - `setup.py` (package config)
   - `LICENSE` (MIT license)
   - `.github/workflows/ci.yml` (CI pipeline)
   - `tests/test_session_connector.py` (tests)
   - `INTELLIJ_SETUP.md` (this guide)

## Step 10: Set Up Branch Protection (Optional but Recommended)

1. On GitHub: **Settings → Branches → Add rule**
2. Branch name pattern: `main`
3. Enable:
   - ✅ Require a pull request before merging
   - ✅ Require status checks to pass before merging
   - ✅ Require branches to be up to date before merging
   - ✅ Include administrators

## Step 11: Run Tests in IntelliJ

1. Right-click `tests/test_session_connector.py` → **Run 'pytest in test_session_connector.py'**
2. Or: **Run → Run...** → Select pytest configuration
3. All tests should pass ✅

## Step 12: Create Development Branch

```bash
# In IntelliJ Terminal (Alt+F12)
git checkout -b develop
git push -u origin develop
```

## Troubleshooting

### "Python SDK not found"
- Install Python from python.org
- In IntelliJ: **File → Project Structure → SDKs → + → Python SDK**

### "Git push rejected"
- Pull first: **Git → Pull** (Ctrl+T)
- Resolve conflicts if any
- Push again

### "Authentication failed"
- Use Personal Access Token (not password)
- Generate at: https://github.com/settings/tokens
- In IntelliJ: **Settings → Version Control → GitHub → Add token**

### "Tests not discovered"
- Right-click `tests` folder → **Mark Directory as → Test Sources Root**
- Ensure pytest is installed: `pip install pytest`

## Quick Commands Reference

| Action | Shortcut | Menu |
|--------|----------|------|
| Commit | Ctrl+K | Git → Commit |
| Push | Ctrl+Shift+K | Git → Push |
| Pull | Ctrl+T | Git → Pull |
| Run | Shift+F10 | Run → Run |
| Debug | Shift+F9 | Run → Debug |
| Terminal | Alt+F12 | View → Tool Windows → Terminal |
| Project Structure | Ctrl+Alt+Shift+S | File → Project Structure |

## Next Steps

- [ ] Add more comprehensive tests
- [ ] Set up dependabot for dependency updates
- [ ] Add pre-commit hooks (black, ruff)
- [ ] Create GitHub Pages documentation
- [ ] Publish to PyPI on tag push

---

**Need help?** Check the [README.md](README.md) for usage examples, or open an issue on GitHub!
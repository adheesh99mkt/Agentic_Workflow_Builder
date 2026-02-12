# ⚠️ Python 3.14 Compatibility Note

## Issue
Python 3.14 is very new (released recently) and some packages don't have pre-built wheels yet, particularly:
- `pydantic-core` (requires Rust compilation)
- Some other packages with C/Rust extensions

## Solution Options

### Option 1: Use Minimal Requirements (RECOMMENDED)
```powershell
pip install -r requirements-minimal.txt
```

This installs only the **essential packages** needed to run the backend:
- FastAPI & Uvicorn (web server)
- SQLAlchemy & asyncpg (database)
- python-jose & cryptography (authentication)
- pydantic (data validation)
- OpenAI (AI features)
- httpx & requests (HTTP clients)

**What's missing:**
- langchain (can add later if needed)
- pandas/numpy (can add later if needed)
- Testing packages (pytest, etc.)
- Code quality tools (black, flake8, mypy)

### Option 2: Downgrade to Python 3.11 or 3.12
```powershell
# Install Python 3.11 or 3.12
# Then create new venv
python3.11 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Option 3: Install Rust Toolchain
If you want to use Python 3.14 with all packages:
1. Install Rust from: https://rustup.rs/
2. Restart terminal
3. Run: `pip install -r requirements.txt`

## Current Status

✅ **Using requirements-minimal.txt**
- All core functionality works
- Can run the backend
- Can create and execute agents
- Missing: langchain (but OpenAI works directly), pandas, testing tools

## Adding Missing Packages Later

If you need langchain or pandas later:
```powershell
pip install langchain langchain-openai
pip install pandas numpy
```

## Recommendation

**For now, use requirements-minimal.txt** to get the backend running. You can add other packages as needed later.

The core AI Platform functionality will work perfectly with the minimal requirements!

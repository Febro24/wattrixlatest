# Fixing Python Path Issues in Django Backend

## Problem

When running `python manage.py runserver` from the `backend` directory, you may encounter:
```
ModuleNotFoundError: No module named 'backend'
```

## Root Cause

Django's settings module is configured as `backend.config.settings`, which requires the parent directory (WATTRIX) to be in Python's path.

## Solutions

### Solution 1: Run from Project Root (Recommended)

Run Django commands from the **WATTRIX root directory**, not from inside `backend`:

```bash
# From WATTRIX root directory
cd D:\git\WATTRIX

# Run server
python backend/manage.py runserver

# Run migrations
python backend/manage.py migrate

# Other commands
python backend/manage.py createsuperuser
python backend/manage.py test
```

### Solution 2: Use the Helper Scripts

**Windows (PowerShell/CMD):**
```bash
# From WATTRIX root
cd D:\git\WATTRIX
backend\run_server.bat
```

**Linux/Mac:**
```bash
# From WATTRIX root
cd /path/to/WATTRIX
bash backend/run_server.sh
```

### Solution 3: Set PYTHONPATH Environment Variable

**Windows PowerShell:**
```powershell
# From WATTRIX root directory
$env:PYTHONPATH = "$PWD"
cd backend
python manage.py runserver
```

**Windows CMD:**
```cmd
# From WATTRIX root directory
set PYTHONPATH=%CD%
cd backend
python manage.py runserver
```

**Linux/Mac:**
```bash
# From WATTRIX root directory
export PYTHONPATH=$PWD
cd backend
python manage.py runserver
```

### Solution 4: Use Python -m (Alternative)

```bash
# From WATTRIX root directory
python -m backend.manage runserver
```

## Verification

To verify the fix works:

```bash
# From WATTRIX root
python backend/manage.py check
```

You should see: `System check identified no issues (0 silenced).`

## Why This Happens

The Django settings are configured as `backend.config.settings`, which means Python needs to find a `backend` module. When you're inside the `backend` directory, Python's current directory is `backend`, so it looks for `backend/backend/config/settings`, which doesn't exist.

By running from the parent directory or setting PYTHONPATH, Python can find the `backend` module correctly.










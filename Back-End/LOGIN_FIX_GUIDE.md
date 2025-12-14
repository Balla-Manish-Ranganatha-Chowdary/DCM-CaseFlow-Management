# Login Fix Guide - Invalid Credentials

## The Problem

You're getting "Invalid credentials" when trying to login because the password hashes in the database don't match the bcrypt hashes your application expects.

## Quick Fix (Recommended)

Just run this one command:

```bash
cd Back-End
fix_login.bat
```

This will:
1. Fix all password hashes
2. Test that credentials work
3. Tell you if everything is ready

## Manual Fix

If the batch file doesn't work, follow these steps:

### Step 1: Activate Virtual Environment
```bash
cd Back-End
venv\Scripts\activate
```

### Step 2: Fix Passwords
```bash
python fix_passwords.py
```

You should see output like:
```
✅ Updated rasesh (rasesh@example.com) - Password verified!
✅ Updated manish (manish@example.com) - Password verified!
...
```

### Step 3: Test Credentials (Optional)
```bash
python test_credentials.py
```

This verifies all passwords work correctly.

### Step 4: Start Backend
```bash
uvicorn main:app --reload
```

### Step 5: Test Login

Open http://127.0.0.1:8000/docs and try logging in with:

**Users:**
- Email: `rasesh@example.com` Password: `rasesh@2004`
- Email: `samarth@example.com` Password: `samarth@2004`
- Email: `bully@example.com` Password: `bully@2004`

**Judges:**
- Email: `manish@example.com` Password: `manish@2004`
- Email: `vade@example.com` Password: `vade@2004`
- Email: `venki@example.com` Password: `venki@2004`

**Admins:**
- Email: `ruthvik@example.com` Password: `ruthvik@2004`
- Email: `mahesh@example.com` Password: `mahesh@2004`
- Email: `vimal@example.com` Password: `vimal@2004`

## Why This Happens

The `database_schema.sql` file contains pre-generated bcrypt hashes, but:
1. Bcrypt generates different hashes each time (by design)
2. The hashes in the SQL file might not match your bcrypt settings
3. Running `fix_passwords.py` generates fresh hashes that will work

## Troubleshooting

### "Module not found" error
```bash
cd Back-End
venv\Scripts\activate
pip install -r requirements.txt
```

### "Database connection error"
1. Make sure XAMPP MySQL is running
2. Check database exists: `python create_database.py`
3. Verify `.env` has: `DATABASE_URL=mysql+pymysql://root:@localhost:3306/case_management`

### Still getting "Invalid credentials"
1. Run `python test_credentials.py` to see which accounts fail
2. Check you're using the correct email/password combination
3. Make sure you're using the right login endpoint:
   - Users: `/auth/login/user`
   - Judges: `/auth/login/judge`
   - Admins: `/auth/login/admin`

## Scripts Available

- `fix_login.bat` - One-click fix for login issues
- `fix_passwords.py` - Regenerate all password hashes
- `test_credentials.py` - Test all login credentials
- `create_database.py` - Create database if missing
- `setup_all.bat` - Complete setup from scratch

## Need More Help?

Check these files:
- `QUICK_FIX.md` - Database setup guide
- `FIX_INSTRUCTIONS.txt` - Quick reference
- `SETUP_GUIDE.md` - Complete setup instructions

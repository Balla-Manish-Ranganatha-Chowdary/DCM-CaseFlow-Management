# Quick Fix Guide - Database Setup

## Problem
You're getting: `(1049, "Unknown database 'management'")`

## Root Cause
The database doesn't exist yet, or the database name in `.env` doesn't match the actual database.

## Solution (Choose One Method)

### Method 1: Using Python Script (Easiest)
```bash
cd Back-End
venv\Scripts\activate
python create_database.py
```

This will:
- Create the `case_management` database
- Check if tables exist
- Tell you next steps

### Method 2: Using XAMPP phpMyAdmin (Recommended)
1. Start XAMPP Control Panel
2. Start MySQL service
3. Click "Admin" button next to MySQL (opens phpMyAdmin)
4. Click "Import" tab
5. Choose file: `Back-End/database_schema.sql`
6. Click "Go" button
7. Done! Database and tables created with sample data

### Method 3: Using MySQL Command Line
```bash
cd Back-End
mysql -u root -p < database_schema.sql
```
(Press Enter if no password, or type your MySQL root password)

## After Database is Created

1. **Start the backend:**
```bash
cd Back-End
venv\Scripts\activate
uvicorn main:app --reload
```

2. **If login doesn't work, fix passwords:**
```bash
python fix_passwords.py
```

## Verify It's Working

Open browser: http://127.0.0.1:8000/docs

You should see the API documentation without errors.

## Login Credentials

**Users:**
- rasesh@example.com / rasesh@2004
- samarth@example.com / samarth@2004
- bully@example.com / bully@2004

**Judges:**
- manish@example.com / manish@2004
- vade@example.com / vade@2004
- venki@example.com / venki@2004

**Admins:**
- ruthvik@example.com / ruthvik@2004
- mahesh@example.com / mahesh@2004
- vimal@example.com / vimal@2004

## Still Having Issues?

Check:
1. ✅ XAMPP MySQL is running (green in XAMPP Control Panel)
2. ✅ Port 3306 is not blocked
3. ✅ `.env` file has: `DATABASE_URL=mysql+pymysql://root:@localhost:3306/case_management`
4. ✅ Virtual environment is activated

# Class Actions Setup Guide

## Problem Identified
- ✅ Backend API fully implemented
- ❌ Database tables NOT created
- ❌ Frontend UI missing

## Solution Steps

### 1. Setup Database Tables (REQUIRED)

Run this command in the Back-End folder:
```bash
setup_class_actions_tables.bat
```

This will create:
- `class_actions` table
- `class_action_members` table

### 2. Verify Backend is Running

Make sure your backend server is running:
```bash
cd Back-End
python main.py
```

The API should be available at: http://localhost:8000

### 3. Start Frontend

```bash
cd Front-End
npm run dev
```

### 4. Access Class Actions

1. Login as a user
2. You'll see a new "Class Actions" card on the dashboard
3. Click it to browse, create, or join class actions

## Features Available

### Browse Class Actions
- View all open class actions
- See member counts and status
- Filter by your joined cases

### Create Class Action
- Fill out title and description
- Upload supporting documents
- Auto-detect complexity from legal sections

### Join Class Action
- View details and members
- Add your statement
- Upload your evidence

### Manage Class Action
- Creators can close membership
- View all members and their documents
- Track case progress

## Testing

Test the backend API:
```bash
cd Back-End
python test_class_actions.py
```

## Troubleshooting

**"Class action not found"**
- Run setup_class_actions_tables.bat first

**"Network error"**
- Make sure backend is running on port 8000
- Check CORS settings in main.py

**Frontend not showing**
- Clear browser cache
- Check console for errors
- Verify routes in App.jsx

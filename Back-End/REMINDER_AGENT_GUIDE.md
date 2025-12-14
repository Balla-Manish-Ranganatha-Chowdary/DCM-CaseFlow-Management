# Reminder Agent - Email Notification System

## Overview
The Reminder Agent automatically sends email notifications to users and judges about upcoming case hearings. It checks for hearings scheduled within the next 24 hours and sends personalized reminders.

## Features

### 🎯 Automated Reminders
- **Daily checks** at 9:00 AM for upcoming hearings
- **Separate emails** for users (case filers) and judges
- **Personalized content** with case details
- **HTML formatted** professional emails

### 📧 Email Content

**For Users (Case Filers):**
- Case number and title
- Hearing date and time
- Complexity level
- Preparation checklist

**For Judges:**
- Case number and title
- Hearing date and time
- Case complexity and priority queue
- Case description and legal sections
- Filer information

## Setup

### 1. Configure Email Settings

Edit your `.env` file and add:

```env
# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-app-password
```

### 2. Gmail Setup (Recommended)

If using Gmail:

1. Go to Google Account Settings
2. Enable 2-Factor Authentication
3. Generate an App Password:
   - Go to Security → 2-Step Verification → App passwords
   - Select "Mail" and your device
   - Copy the 16-character password
4. Use this app password in `SENDER_PASSWORD`

### 3. Install Dependencies

```bash
pip install schedule
```

Or run:
```bash
pip install -r requirements.txt
```

## Usage

### Option 1: Background Scheduler (Recommended)

Run the scheduler as a separate process:

```bash
# Windows
start_reminder_scheduler.bat

# Linux/Mac
python -m app.scheduler_task
```

This will:
- Check for upcoming hearings daily at 9:00 AM
- Run continuously in the background
- Send reminders automatically

### Option 2: API Endpoints

#### Check and Send Reminders
```http
POST /api/reminders/check-and-send
```

Manually trigger a reminder check (runs in background).

#### Send Immediate Reminder
```http
POST /api/reminders/send/{case_id}
```

Send immediate reminder for a specific case (useful for testing).

#### Check Status
```http
GET /api/reminders/status
```

Check if the reminder agent is properly configured.

## Testing

### Test with Demo Mode

If email credentials are not configured, the agent runs in **demo mode**:
- Prints email content to console
- Doesn't actually send emails
- Useful for testing logic

### Test Specific Case

```bash
curl -X POST http://localhost:8000/api/reminders/send/1
```

### Check Configuration

```bash
curl http://localhost:8000/api/reminders/status
```

## Email Templates

### User Reminder Example
```
Subject: Reminder: Your Case Hearing Tomorrow - CASE-20241210123456

Dear John Doe,

This is a reminder that your case hearing is scheduled for tomorrow.

Case Details:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Case Number: CASE-20241210123456
Title: Property Dispute
Complexity: Moderate
Status: Scheduled

Hearing Schedule:
Date: December 11, 2024
Time: 10:00 AM

Please ensure you:
✓ Arrive 15 minutes early
✓ Bring all relevant documents
✓ Review your case details beforehand
```

### Judge Reminder Example
```
Subject: Reminder: Case Hearing Tomorrow - CASE-20241210123456

Dear Judge Smith,

This is a reminder that you have a case hearing scheduled for tomorrow.

Case Details:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Case Number: CASE-20241210123456
Title: Property Dispute
Complexity: Moderate
Status: Scheduled
Priority Queue: 2

Hearing Schedule:
Date: December 11, 2024
Time: 10:00 AM

Legal Sections Involved:
Section 420, Section 120B, Section 34
```

## Scheduling Logic

The agent sends reminders for:
- Cases with `scheduled_date` = tomorrow
- Status: `SCHEDULED` or `IN_PROGRESS`
- Both user and judge have valid email addresses

## Troubleshooting

### Emails Not Sending

1. **Check configuration:**
   ```bash
   curl http://localhost:8000/api/reminders/status
   ```

2. **Verify credentials:**
   - Ensure `SENDER_EMAIL` and `SENDER_PASSWORD` are set
   - For Gmail, use App Password, not regular password

3. **Check SMTP settings:**
   - Gmail: `smtp.gmail.com:587`
   - Outlook: `smtp-mail.outlook.com:587`
   - Yahoo: `smtp.mail.yahoo.com:587`

### Demo Mode

If you see "📧 [DEMO MODE]" in logs:
- Email credentials are not configured
- Emails are printed to console instead
- Set `SENDER_EMAIL` and `SENDER_PASSWORD` in `.env`

### No Reminders Sent

- Check if there are cases scheduled for tomorrow
- Verify case status is `SCHEDULED` or `IN_PROGRESS`
- Ensure users/judges have email addresses in database

## Production Deployment

### Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Daily at 9:00 AM
4. Action: Start Program
   - Program: `C:\path\to\venv\Scripts\python.exe`
   - Arguments: `-m app.scheduler_task`
   - Start in: `C:\path\to\Back-End`

### Linux Cron Job

```bash
# Edit crontab
crontab -e

# Add line (runs daily at 9:00 AM)
0 9 * * * cd /path/to/Back-End && /path/to/venv/bin/python -m app.scheduler_task
```

### Docker

```dockerfile
# Add to your Dockerfile
CMD ["python", "-m", "app.scheduler_task"]
```

## API Integration

### Frontend Integration

```javascript
// Check reminder status
const checkStatus = async () => {
  const response = await fetch('/api/reminders/status');
  const data = await response.json();
  console.log('Reminder agent:', data.enabled ? 'Enabled' : 'Disabled');
};

// Trigger manual check
const sendReminders = async () => {
  await fetch('/api/reminders/check-and-send', { method: 'POST' });
  console.log('Reminder check initiated');
};

// Send immediate reminder for case
const sendCaseReminder = async (caseId) => {
  const response = await fetch(`/api/reminders/send/${caseId}`, { 
    method: 'POST' 
  });
  const data = await response.json();
  console.log('Reminder sent:', data);
};
```

## Security Notes

- Never commit `.env` file with real credentials
- Use app-specific passwords, not account passwords
- Rotate passwords regularly
- Consider using environment variables in production
- Implement rate limiting for API endpoints

## Future Enhancements

- [ ] SMS notifications
- [ ] Configurable reminder timing (1 day, 1 week, etc.)
- [ ] Reminder history tracking
- [ ] Email delivery status tracking
- [ ] Custom email templates
- [ ] Multi-language support
- [ ] Reminder preferences per user

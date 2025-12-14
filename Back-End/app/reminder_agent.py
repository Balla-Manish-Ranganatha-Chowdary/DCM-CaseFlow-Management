"""
Reminder Agent - Automated Email Notifications for Case Hearings

This agent sends email reminders to users and judges about upcoming hearings.
Runs as a background task checking for hearings scheduled within the next 24 hours.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models import Case, User
from app.enums import CaseStatus
import os
from typing import List, Tuple


class ReminderAgent:
    """Agent for sending automated email reminders about case hearings"""
    
    def __init__(self):
        # Email configuration from environment variables
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.sender_email = os.getenv("SENDER_EMAIL", "")
        self.sender_password = os.getenv("SENDER_PASSWORD", "")
        self.enabled = bool(self.sender_email and self.sender_password)
        
        if not self.enabled:
            print("⚠️ Reminder Agent: Email credentials not configured. Set SENDER_EMAIL and SENDER_PASSWORD in .env")
    
    def send_email(self, recipient_email: str, subject: str, body: str) -> bool:
        """Send an email to a recipient"""
        if not self.enabled:
            print(f"📧 [DEMO MODE] Would send email to {recipient_email}")
            print(f"   Subject: {subject}")
            print(f"   Body: {body[:100]}...")
            return True
        
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.sender_email
            message["To"] = recipient_email
            
            # Add HTML and plain text versions
            text_part = MIMEText(body, "plain")
            html_part = MIMEText(self._create_html_body(body), "html")
            
            message.attach(text_part)
            message.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(message)
            
            print(f"✅ Email sent to {recipient_email}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email to {recipient_email}: {e}")
            return False
    
    def _create_html_body(self, text_body: str) -> str:
        """Convert plain text to HTML email"""
        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px;">
                        DCM Caseflow Management System
                    </h2>
                    <div style="background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin: 20px 0;">
                        {text_body.replace(chr(10), '<br>')}
                    </div>
                    <p style="color: #7f8c8d; font-size: 12px; margin-top: 30px;">
                        This is an automated reminder from DCM Caseflow Management System.
                    </p>
                </div>
            </body>
        </html>
        """
        return html
    
    def create_user_reminder(self, case: Case, user: User) -> Tuple[str, str]:
        """Create reminder email content for case filer (user)"""
        subject = f"Reminder: Your Case Hearing Tomorrow - {case.case_number}"
        
        body = f"""Dear {user.full_name},

This is a reminder that your case hearing is scheduled for tomorrow.

Case Details:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Case Number: {case.case_number}
Title: {case.title}
Complexity: {case.complexity.value.replace('_', ' ').title()}
Status: {case.status.value.title()}

Hearing Schedule:
Date: {case.scheduled_date.strftime('%B %d, %Y') if case.scheduled_date else 'TBD'}
Time: {case.scheduled_time.strftime('%I:%M %p') if case.scheduled_time else 'TBD'}

Please ensure you:
✓ Arrive 15 minutes early
✓ Bring all relevant documents
✓ Review your case details beforehand

If you need to reschedule or have questions, please contact the court office immediately.

Best regards,
DCM Caseflow Management System
"""
        return subject, body
    
    def create_judge_reminder(self, case: Case, judge: User) -> Tuple[str, str]:
        """Create reminder email content for assigned judge"""
        subject = f"Reminder: Case Hearing Tomorrow - {case.case_number}"
        
        body = f"""Dear Judge {judge.full_name},

This is a reminder that you have a case hearing scheduled for tomorrow.

Case Details:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Case Number: {case.case_number}
Title: {case.title}
Complexity: {case.complexity.value.replace('_', ' ').title()}
Status: {case.status.value.title()}
Priority Queue: {case.priority_queue}

Hearing Schedule:
Date: {case.scheduled_date.strftime('%B %d, %Y') if case.scheduled_date else 'TBD'}
Time: {case.scheduled_time.strftime('%I:%M %p') if case.scheduled_time else 'TBD'}

Case Description:
{case.description[:200]}{'...' if len(case.description) > 200 else ''}

Legal Sections Involved:
{case.sections if case.sections else 'Not specified'}

Filed by: {case.user.full_name if case.user else 'Unknown'}
Filed on: {case.filed_at.strftime('%B %d, %Y') if case.filed_at else 'Unknown'}

Please review the case file before the hearing.

Best regards,
DCM Caseflow Management System
"""
        return subject, body
    
    def check_and_send_reminders(self, db: Session) -> dict:
        """
        Check for upcoming hearings and send reminders
        Sends reminders for hearings scheduled within the next 24 hours
        """
        print("🔔 Reminder Agent: Checking for upcoming hearings...")
        
        # Calculate tomorrow's date range
        now = datetime.now()
        tomorrow_start = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        tomorrow_end = tomorrow_start + timedelta(days=1)
        
        # Find cases with hearings tomorrow
        upcoming_cases = db.query(Case).filter(
            Case.scheduled_date >= tomorrow_start.date(),
            Case.scheduled_date < tomorrow_end.date(),
            Case.status.in_([CaseStatus.SCHEDULED, CaseStatus.IN_PROGRESS])
        ).all()
        
        results = {
            "total_cases": len(upcoming_cases),
            "user_emails_sent": 0,
            "judge_emails_sent": 0,
            "failed_emails": 0,
            "cases_processed": []
        }
        
        for case in upcoming_cases:
            case_result = {
                "case_number": case.case_number,
                "user_email_sent": False,
                "judge_email_sent": False
            }
            
            # Send reminder to user (case filer)
            if case.user and case.user.email:
                subject, body = self.create_user_reminder(case, case.user)
                if self.send_email(case.user.email, subject, body):
                    results["user_emails_sent"] += 1
                    case_result["user_email_sent"] = True
                else:
                    results["failed_emails"] += 1
            
            # Send reminder to judge
            if case.judge and case.judge.email:
                subject, body = self.create_judge_reminder(case, case.judge)
                if self.send_email(case.judge.email, subject, body):
                    results["judge_emails_sent"] += 1
                    case_result["judge_email_sent"] = True
                else:
                    results["failed_emails"] += 1
            
            results["cases_processed"].append(case_result)
        
        print(f"✅ Reminder Agent: Processed {results['total_cases']} cases")
        print(f"   📧 User emails sent: {results['user_emails_sent']}")
        print(f"   📧 Judge emails sent: {results['judge_emails_sent']}")
        print(f"   ❌ Failed emails: {results['failed_emails']}")
        
        return results
    
    def send_immediate_reminder(self, case: Case, db: Session) -> dict:
        """
        Send immediate reminder for a specific case
        Useful for manual triggers or testing
        """
        results = {
            "case_number": case.case_number,
            "user_email_sent": False,
            "judge_email_sent": False
        }
        
        # Send to user
        if case.user and case.user.email:
            subject, body = self.create_user_reminder(case, case.user)
            results["user_email_sent"] = self.send_email(case.user.email, subject, body)
        
        # Send to judge
        if case.judge and case.judge.email:
            subject, body = self.create_judge_reminder(case, case.judge)
            results["judge_email_sent"] = self.send_email(case.judge.email, subject, body)
        
        return results

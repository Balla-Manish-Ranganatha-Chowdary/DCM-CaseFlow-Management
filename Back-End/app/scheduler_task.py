"""
Background Scheduler Task

Runs periodic tasks like checking for upcoming hearings and sending reminders.
Can be run as a separate process or scheduled via cron/task scheduler.
"""

import time
import schedule
from app.database import SessionLocal
from app.reminder_agent import ReminderAgent


def run_reminder_check():
    """Check for upcoming hearings and send reminders"""
    print("⏰ Running scheduled reminder check...")
    db = SessionLocal()
    try:
        agent = ReminderAgent()
        results = agent.check_and_send_reminders(db)
        print(f"✅ Reminder check completed: {results['total_cases']} cases processed")
    except Exception as e:
        print(f"❌ Error in reminder check: {e}")
    finally:
        db.close()


def start_scheduler():
    """
    Start the background scheduler
    Runs reminder checks daily at 9:00 AM
    """
    print("🚀 Starting Reminder Scheduler...")
    print("📅 Reminders will be checked daily at 9:00 AM")
    
    # Schedule daily reminder check at 9:00 AM
    schedule.every().day.at("09:00").do(run_reminder_check)
    
    # For testing: also run every hour
    # schedule.every().hour.do(run_reminder_check)
    
    # Run immediately on startup
    run_reminder_check()
    
    # Keep running
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute


if __name__ == "__main__":
    start_scheduler()

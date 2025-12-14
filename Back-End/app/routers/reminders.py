"""
Reminder API Endpoints

Provides endpoints for managing email reminders for case hearings
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Case
from app.reminder_agent import ReminderAgent

router = APIRouter()


@router.post("/check-and-send")
async def check_and_send_reminders(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Check for upcoming hearings and send reminders
    Runs in background to avoid blocking the request
    """
    def send_reminders():
        agent = ReminderAgent()
        return agent.check_and_send_reminders(db)
    
    background_tasks.add_task(send_reminders)
    
    return {
        "success": True,
        "message": "Reminder check initiated in background"
    }


@router.post("/send/{case_id}")
async def send_case_reminder(
    case_id: int,
    db: Session = Depends(get_db)
):
    """
    Send immediate reminder for a specific case
    Useful for testing or manual triggers
    """
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    agent = ReminderAgent()
    results = agent.send_immediate_reminder(case, db)
    
    return {
        "success": True,
        "case_number": results["case_number"],
        "user_email_sent": results["user_email_sent"],
        "judge_email_sent": results["judge_email_sent"]
    }


@router.get("/status")
async def get_reminder_status():
    """
    Check if reminder agent is properly configured
    """
    agent = ReminderAgent()
    
    return {
        "enabled": agent.enabled,
        "smtp_server": agent.smtp_server,
        "smtp_port": agent.smtp_port,
        "sender_email": agent.sender_email if agent.enabled else "Not configured",
        "message": "Reminder agent is ready" if agent.enabled else "Configure SENDER_EMAIL and SENDER_PASSWORD in .env"
    }

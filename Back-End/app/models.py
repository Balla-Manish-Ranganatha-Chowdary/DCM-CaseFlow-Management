from sqlalchemy import Column, Integer, String, DateTime, Text, Enum, ForeignKey, Date, Time, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
from app.enums import CaseComplexity, CaseStatus

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    cases = relationship("Case", back_populates="user")
    created_class_actions = relationship("ClassAction", back_populates="creator")
    class_action_memberships = relationship("ClassActionMember", back_populates="user")

class Judge(Base):
    __tablename__ = "judges"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    cases = relationship("Case", back_populates="judge")
    schedules = relationship("JudgeSchedule", back_populates="judge")

class Admin(Base):
    __tablename__ = "admins"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Case(Base):
    __tablename__ = "cases"
    
    id = Column(Integer, primary_key=True, index=True)
    case_number = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    sections = Column(Text, nullable=True)  # Comma-separated legal sections
    complexity = Column(Enum(CaseComplexity, values_callable=lambda x: [e.value for e in x]), nullable=False)
    status = Column(Enum(CaseStatus, values_callable=lambda x: [e.value for e in x]), default=CaseStatus.PENDING)
    priority_score = Column(Integer, default=0)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    judge_id = Column(Integer, ForeignKey("judges.id"), nullable=True)
    
    filed_at = Column(DateTime(timezone=True), server_default=func.now())
    scheduled_date = Column(Date, nullable=True)
    scheduled_time = Column(Time, nullable=True)
    estimated_duration = Column(Integer, nullable=True)  # in minutes
    
    # File upload support
    document_path = Column(String(500), nullable=True)
    document_filename = Column(String(200), nullable=True)
    
    # Judgment details
    judgment = Column(Text, nullable=True)
    judgment_date = Column(DateTime(timezone=True), nullable=True)
    closed_at = Column(DateTime(timezone=True), nullable=True)
    
    user = relationship("User", back_populates="cases")
    judge = relationship("Judge", back_populates="cases")
    hearings = relationship("Hearing", back_populates="case")

class Hearing(Base):
    __tablename__ = "hearings"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    hearing_number = Column(Integer, nullable=False)
    scheduled_date = Column(Date, nullable=False)
    scheduled_time = Column(Time, nullable=False)
    duration = Column(Integer, nullable=False)  # in minutes
    status = Column(String(50), default="scheduled")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    case = relationship("Case", back_populates="hearings")

class JudgeSchedule(Base):
    __tablename__ = "judge_schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    judge_id = Column(Integer, ForeignKey("judges.id"), nullable=False)
    date = Column(Date, nullable=False, index=True)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    is_available = Column(Boolean, default=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=True)
    notes = Column(String(200), nullable=True)
    
    judge = relationship("Judge", back_populates="schedules")
    
    class Config:
        indexes = [
            {"fields": ["judge_id", "date"], "unique": False}
        ]


class ClassAction(Base):
    """Class Action Lawsuit - Multiple users can join"""
    __tablename__ = "class_actions"
    
    id = Column(Integer, primary_key=True, index=True)
    case_number = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    sections = Column(Text, nullable=True)  # Legal sections involved
    complexity = Column(Enum(CaseComplexity, values_callable=lambda x: [e.value for e in x]), nullable=False)
    status = Column(Enum(CaseStatus, values_callable=lambda x: [e.value for e in x]), default=CaseStatus.PENDING)
    
    # Creator information
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Case details
    judge_id = Column(Integer, ForeignKey("judges.id"), nullable=True)
    filed_at = Column(DateTime(timezone=True), server_default=func.now())
    scheduled_date = Column(Date, nullable=True)
    scheduled_time = Column(Time, nullable=True)
    
    # Class action specific
    member_count = Column(Integer, default=1)  # Starts with creator
    is_open = Column(Boolean, default=True)  # Can new members join?
    
    # Judgment
    judgment = Column(Text, nullable=True)
    judgment_date = Column(DateTime(timezone=True), nullable=True)
    closed_at = Column(DateTime(timezone=True), nullable=True)
    
    creator = relationship("User", back_populates="created_class_actions")
    judge = relationship("Judge")
    members = relationship("ClassActionMember", back_populates="class_action")


class ClassActionMember(Base):
    """Members who joined a class action lawsuit"""
    __tablename__ = "class_action_members"
    
    id = Column(Integer, primary_key=True, index=True)
    class_action_id = Column(Integer, ForeignKey("class_actions.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Member's supporting document
    document_path = Column(String(500), nullable=True)
    document_filename = Column(String(200), nullable=True)
    
    # Additional details from member
    statement = Column(Text, nullable=True)  # Member's statement/reason for joining
    
    joined_at = Column(DateTime(timezone=True), server_default=func.now())
    
    class_action = relationship("ClassAction", back_populates="members")
    user = relationship("User", back_populates="class_action_memberships")

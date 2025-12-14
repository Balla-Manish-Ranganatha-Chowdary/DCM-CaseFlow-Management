"""
Class Action Lawsuit API Endpoints

Allows users to create and join class action lawsuits
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ClassAction, ClassActionMember, User, Judge
from app.enums import CaseComplexity, CaseStatus
from app.schemas import ClassActionResponse, ClassActionWithMembers, ClassActionMemberResponse
from app.rag_agent import RAGAgent
from typing import List, Optional
from datetime import datetime
import os
import uuid

router = APIRouter()

UPLOAD_DIR = "uploads/class_actions"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def generate_class_action_number() -> str:
    """Generate unique class action case number"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"CA-{timestamp}"


def calculate_complexity_from_sections(sections_str: str) -> CaseComplexity:
    """Calculate complexity based on legal sections"""
    if not sections_str:
        return CaseComplexity.COMPLEX  # Default for class actions
    
    sections = [s.strip() for s in sections_str.split(',') if s.strip()]
    num_sections = len(sections)
    
    if num_sections <= 2:
        return CaseComplexity.MODERATE
    elif num_sections <= 4:
        return CaseComplexity.COMPLEX
    else:
        return CaseComplexity.HIGHLY_COMPLEX


@router.post("/create", response_model=ClassActionResponse, status_code=status.HTTP_201_CREATED)
async def create_class_action(
    title: str = Form(...),
    description: str = Form(...),
    sections: str = Form(default=""),
    complexity: Optional[str] = Form(None),
    user_id: int = Form(...),
    document: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """
    Create a new class action lawsuit
    
    The creator automatically becomes the first member
    Supports PDF upload for automatic section extraction
    """
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        extracted_sections = []
        case_complexity = None
        sections_str = sections
        document_path = None
        document_filename = None
        
        # Handle PDF upload and RAG analysis
        if document and document.filename:
            try:
                file_extension = document.filename.split('.')[-1] if '.' in document.filename else 'bin'
                unique_filename = f"{uuid.uuid4()}.{file_extension}"
                document_path = os.path.join(UPLOAD_DIR, unique_filename)
                document_filename = document.filename
                
                content = await document.read()
                with open(document_path, 'wb') as f:
                    f.write(content)
                
                if file_extension.lower() == 'pdf':
                    print(f"🤖 RAG Agent: Analyzing class action PDF...")
                    rag_agent = RAGAgent()
                    extracted_sections, case_complexity, sections_str = rag_agent.analyze_pdf(
                        document_path, 
                        description
                    )
                    print(f"✅ RAG Agent: Extracted {len(extracted_sections)} sections")
                
            except Exception as e:
                print(f"File upload/analysis error: {e}")
                document_path = None
                document_filename = None
        
        # Determine complexity
        if not case_complexity:
            if complexity:
                try:
                    case_complexity = CaseComplexity(complexity)
                except ValueError:
                    raise HTTPException(status_code=400, detail=f"Invalid complexity: {complexity}")
            else:
                case_complexity = calculate_complexity_from_sections(sections_str)
        
        # Create class action
        new_class_action = ClassAction(
            case_number=generate_class_action_number(),
            title=title,
            description=description,
            sections=sections_str if sections_str else None,
            complexity=case_complexity,
            creator_id=user_id,
            status=CaseStatus.PENDING,
            member_count=1,
            is_open=True
        )
        
        db.add(new_class_action)
        db.commit()
        db.refresh(new_class_action)
        
        # Add creator as first member
        creator_member = ClassActionMember(
            class_action_id=new_class_action.id,
            user_id=user_id,
            document_path=document_path,
            document_filename=document_filename,
            statement="Class action creator"
        )
        
        db.add(creator_member)
        db.commit()
        db.refresh(new_class_action)
        
        print(f"✅ Class action created: {new_class_action.case_number}")
        return new_class_action
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error creating class action: {e}")
        raise HTTPException(status_code=500, detail=f"Error creating class action: {str(e)}")


@router.get("/", response_model=List[ClassActionResponse])
def get_all_class_actions(
    include_closed: bool = False,
    db: Session = Depends(get_db)
):
    """
    Get all class action lawsuits
    
    By default, only shows open cases that users can join
    Set include_closed=true to see all cases
    """
    query = db.query(ClassAction)
    
    if not include_closed:
        query = query.filter(ClassAction.is_open == True)
    
    class_actions = query.order_by(ClassAction.filed_at.desc()).all()
    return class_actions


@router.get("/{class_action_id}", response_model=ClassActionWithMembers)
def get_class_action_details(
    class_action_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed information about a class action including all members"""
    class_action = db.query(ClassAction).filter(ClassAction.id == class_action_id).first()
    
    if not class_action:
        raise HTTPException(status_code=404, detail="Class action not found")
    
    return class_action


@router.post("/{class_action_id}/join", response_model=ClassActionMemberResponse)
async def join_class_action(
    class_action_id: int,
    user_id: int = Form(...),
    statement: Optional[str] = Form(None),
    document: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """
    Join an existing class action lawsuit
    
    Users can provide:
    - A statement explaining why they're joining
    - A supporting document (PDF, etc.)
    """
    try:
        # Verify class action exists and is open
        class_action = db.query(ClassAction).filter(ClassAction.id == class_action_id).first()
        if not class_action:
            raise HTTPException(status_code=404, detail="Class action not found")
        
        if not class_action.is_open:
            raise HTTPException(status_code=400, detail="This class action is no longer accepting new members")
        
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Check if user already joined
        existing_member = db.query(ClassActionMember).filter(
            ClassActionMember.class_action_id == class_action_id,
            ClassActionMember.user_id == user_id
        ).first()
        
        if existing_member:
            raise HTTPException(status_code=400, detail="You have already joined this class action")
        
        document_path = None
        document_filename = None
        
        # Handle document upload
        if document and document.filename:
            try:
                file_extension = document.filename.split('.')[-1] if '.' in document.filename else 'bin'
                unique_filename = f"{uuid.uuid4()}.{file_extension}"
                document_path = os.path.join(UPLOAD_DIR, unique_filename)
                document_filename = document.filename
                
                content = await document.read()
                with open(document_path, 'wb') as f:
                    f.write(content)
                
                print(f"✅ Document uploaded: {document_filename}")
                
            except Exception as e:
                print(f"File upload error: {e}")
                document_path = None
                document_filename = None
        
        # Add user as member
        new_member = ClassActionMember(
            class_action_id=class_action_id,
            user_id=user_id,
            document_path=document_path,
            document_filename=document_filename,
            statement=statement
        )
        
        db.add(new_member)
        
        # Update member count
        class_action.member_count += 1
        
        db.commit()
        db.refresh(new_member)
        
        print(f"✅ User {user_id} joined class action {class_action.case_number}")
        print(f"   Total members: {class_action.member_count}")
        
        return new_member
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error joining class action: {e}")
        raise HTTPException(status_code=500, detail=f"Error joining class action: {str(e)}")


@router.get("/{class_action_id}/members", response_model=List[ClassActionMemberResponse])
def get_class_action_members(
    class_action_id: int,
    db: Session = Depends(get_db)
):
    """Get all members of a class action lawsuit"""
    class_action = db.query(ClassAction).filter(ClassAction.id == class_action_id).first()
    
    if not class_action:
        raise HTTPException(status_code=404, detail="Class action not found")
    
    members = db.query(ClassActionMember).filter(
        ClassActionMember.class_action_id == class_action_id
    ).order_by(ClassActionMember.joined_at).all()
    
    return members


@router.get("/user/{user_id}/joined", response_model=List[ClassActionResponse])
def get_user_class_actions(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get all class actions a user has joined or created"""
    # Get class actions where user is a member
    memberships = db.query(ClassActionMember).filter(
        ClassActionMember.user_id == user_id
    ).all()
    
    class_action_ids = [m.class_action_id for m in memberships]
    
    class_actions = db.query(ClassAction).filter(
        ClassAction.id.in_(class_action_ids)
    ).order_by(ClassAction.filed_at.desc()).all()
    
    return class_actions


@router.post("/{class_action_id}/close")
def close_class_action(
    class_action_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Close a class action to new members
    Only the creator can close it
    """
    class_action = db.query(ClassAction).filter(ClassAction.id == class_action_id).first()
    
    if not class_action:
        raise HTTPException(status_code=404, detail="Class action not found")
    
    if class_action.creator_id != user_id:
        raise HTTPException(status_code=403, detail="Only the creator can close this class action")
    
    class_action.is_open = False
    db.commit()
    
    return {
        "success": True,
        "message": f"Class action {class_action.case_number} is now closed to new members",
        "member_count": class_action.member_count
    }


@router.delete("/{class_action_id}/leave")
def leave_class_action(
    class_action_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Leave a class action lawsuit
    Creator cannot leave their own class action
    """
    class_action = db.query(ClassAction).filter(ClassAction.id == class_action_id).first()
    
    if not class_action:
        raise HTTPException(status_code=404, detail="Class action not found")
    
    if class_action.creator_id == user_id:
        raise HTTPException(status_code=400, detail="Creator cannot leave their own class action")
    
    member = db.query(ClassActionMember).filter(
        ClassActionMember.class_action_id == class_action_id,
        ClassActionMember.user_id == user_id
    ).first()
    
    if not member:
        raise HTTPException(status_code=404, detail="You are not a member of this class action")
    
    # Delete member record
    db.delete(member)
    
    # Update member count
    class_action.member_count -= 1
    
    db.commit()
    
    return {
        "success": True,
        "message": "You have left the class action",
        "remaining_members": class_action.member_count
    }

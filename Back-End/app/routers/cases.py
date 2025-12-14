from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models import Case, User
from app.enums import CaseComplexity, CaseStatus
from app.schemas import CaseCreate, CaseResponse
from app.scheduler import MultiLevelQueueScheduler
from app.rag_agent import RAGAgent
from typing import List, Optional
from datetime import datetime
import os
import uuid

router = APIRouter()

# Create uploads directory if it doesn't exist
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def generate_case_number() -> str:
    """Generate unique case number"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"CASE-{timestamp}"

def calculate_complexity_from_sections(sections_str: str) -> CaseComplexity:
    """
    Calculate case complexity based on number of legal sections involved
    Following P-MLQ rubric:
    - 1-2 sections: simple
    - 3-4 sections: moderate  
    - 5-7 sections: complex
    - 8+ sections: highly_complex
    """
    if not sections_str:
        return CaseComplexity.SIMPLE
    
    sections = [s.strip() for s in sections_str.split(',') if s.strip()]
    num_sections = len(sections)
    
    if num_sections <= 2:
        return CaseComplexity.SIMPLE
    elif num_sections <= 4:
        return CaseComplexity.MODERATE
    elif num_sections <= 7:
        return CaseComplexity.COMPLEX
    else:
        return CaseComplexity.HIGHLY_COMPLEX

@router.post("/file", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def file_case(
    title: str = Form(...),
    description: str = Form(...),
    sections: str = Form(default=""),
    complexity: Optional[str] = Form(None),
    user_id: int = Form(...),
    document: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """
    File a new case with optional document upload
    
    NEW: RAG Agent Integration
    - If PDF is uploaded, automatically extracts legal sections
    - Calculates complexity based on extracted sections and description
    - No manual section entry required!
    
    Supports three modes:
    1. RAG Mode (NEW): Upload PDF -> Auto-extract sections -> Auto-calculate complexity
    2. Auto-calculate: Provide sections -> Auto-calculate complexity
    3. Manual (legacy): Provide complexity directly
    """
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Initialize variables
        extracted_sections = []
        case_complexity = None
        sections_str = sections
        document_path = None
        document_filename = None
        
        # Handle file upload and RAG analysis
        if document and document.filename:
            try:
                # Generate unique filename
                file_extension = document.filename.split('.')[-1] if '.' in document.filename else 'bin'
                unique_filename = f"{uuid.uuid4()}.{file_extension}"
                document_path = os.path.join(UPLOAD_DIR, unique_filename)
                document_filename = document.filename
                
                # Save file
                content = await document.read()
                with open(document_path, 'wb') as f:
                    f.write(content)
                
                # RAG Agent: Extract sections from PDF if it's a PDF file
                if file_extension.lower() == 'pdf':
                    print(f"🤖 RAG Agent: Analyzing PDF document...")
                    rag_agent = RAGAgent()
                    extracted_sections, case_complexity, sections_str = rag_agent.analyze_pdf(
                        document_path, 
                        description
                    )
                    print(f"✅ RAG Agent: Extracted {len(extracted_sections)} sections: {extracted_sections}")
                    print(f"✅ RAG Agent: Calculated complexity: {case_complexity}")
                
            except Exception as e:
                print(f"File upload/analysis error: {e}")
                # Continue without document if upload fails
                document_path = None
                document_filename = None
        
        # Determine complexity if not already set by RAG agent
        if not case_complexity:
            if complexity:
                # Manual complexity provided (legacy support)
                try:
                    case_complexity = CaseComplexity(complexity)
                    print(f"DEBUG: Using manual complexity: {case_complexity}")
                except ValueError:
                    raise HTTPException(status_code=400, detail=f"Invalid complexity value: {complexity}")
            else:
                # Calculate complexity from sections (auto-calculate mode)
                case_complexity = calculate_complexity_from_sections(sections_str)
                print(f"DEBUG: Calculated complexity from sections: {case_complexity}")
        
        print(f"DEBUG: Final complexity: {case_complexity}, type: {type(case_complexity)}, value: {case_complexity.value}")
        
        # Create case
        new_case = Case(
            case_number=generate_case_number(),
            title=title,
            description=description,
            sections=sections_str if sections_str else None,
            complexity=case_complexity,
            user_id=user_id,
            status=CaseStatus.PENDING,
            document_path=document_path,
            document_filename=document_filename
        )
        
        db.add(new_case)
        db.commit()
        db.refresh(new_case)
        
        # Schedule the case using multi-level queue algorithm
        try:
            scheduler = MultiLevelQueueScheduler(db)
            scheduled = scheduler.schedule_case(new_case)
            
            if not scheduled:
                # Case is filed but not scheduled yet
                print("Warning: Case filed but not scheduled")
        except Exception as e:
            print(f"Scheduling error: {e}")
            # Continue even if scheduling fails
        
        db.refresh(new_case)
        return new_case
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error filing case: {e}")
        raise HTTPException(status_code=500, detail=f"Error filing case: {str(e)}")

@router.get("/user/{user_id}", response_model=List[CaseResponse])
def get_user_cases(user_id: int, db: Session = Depends(get_db)):
    """Get all cases filed by a user"""
    cases = db.query(Case).filter(Case.user_id == user_id).order_by(Case.filed_at.desc()).all()
    return cases

@router.get("/judge/{judge_id}", response_model=List[CaseResponse])
def get_judge_cases(judge_id: int, db: Session = Depends(get_db)):
    """Get all cases assigned to a judge"""
    cases = db.query(Case).filter(
        Case.judge_id == judge_id
    ).order_by(Case.scheduled_date, Case.scheduled_time).all()
    return cases

@router.get("/{case_id}", response_model=CaseResponse)
def get_case(case_id: int, db: Session = Depends(get_db)):
    """Get case details"""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return case

@router.post("/file-json", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def file_case_json(
    case_data: CaseCreate,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    File a new case using JSON (legacy endpoint for old frontend)
    Accepts complexity directly from user selection
    """
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Use the complexity provided by user
        print(f"DEBUG: JSON endpoint - Using provided complexity: {case_data.complexity}")
        
        # Create case
        new_case = Case(
            case_number=generate_case_number(),
            title=case_data.title,
            description=case_data.description,
            sections=None,
            complexity=case_data.complexity,
            user_id=user_id,
            status=CaseStatus.PENDING
        )
        
        db.add(new_case)
        db.commit()
        db.refresh(new_case)
        
        # Schedule the case
        try:
            scheduler = MultiLevelQueueScheduler(db)
            scheduled = scheduler.schedule_case(new_case)
            
            if not scheduled:
                print("Warning: Case filed but not scheduled")
        except Exception as e:
            print(f"Scheduling error: {e}")
        
        db.refresh(new_case)
        return new_case
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error filing case: {e}")
        raise HTTPException(status_code=500, detail=f"Error filing case: {str(e)}")

@router.get("/", response_model=List[CaseResponse])
def get_all_cases(db: Session = Depends(get_db)):
    """Get all cases (admin only)"""
    cases = db.query(Case).order_by(Case.filed_at.desc()).all()
    return cases

@router.post("/analyze-document")
async def analyze_document(
    document: UploadFile = File(...),
    description: str = Form(default="")
):
    """
    Test endpoint: Analyze a PDF document using RAG agent
    Returns extracted sections and calculated complexity without filing a case
    """
    try:
        if not document.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Check if PDF
        file_extension = document.filename.split('.')[-1] if '.' in document.filename else ''
        if file_extension.lower() != 'pdf':
            raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
        # Read file content
        content = await document.read()
        
        # Analyze with RAG agent
        rag_agent = RAGAgent()
        extracted_sections, complexity, sections_str = rag_agent.analyze_pdf_bytes(content, description)
        
        return {
            "success": True,
            "extracted_sections": extracted_sections,
            "sections_count": len(extracted_sections),
            "calculated_complexity": complexity.value,
            "formatted_sections": sections_str,
            "message": f"Successfully extracted {len(extracted_sections)} legal sections"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error analyzing document: {e}")
        raise HTTPException(status_code=500, detail=f"Error analyzing document: {str(e)}")

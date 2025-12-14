"""
RAG Agent for Legal Document Analysis
Extracts legal sections from PDFs and calculates case complexity
"""

import re
from typing import List, Tuple, Optional
from app.enums import CaseComplexity
import PyPDF2
import io

class LegalSectionExtractor:
    """
    Extracts legal sections from PDF documents using pattern matching
    Supports multiple legal section formats:
    - Section 420, Section 302
    - IPC 420, IPC 302
    - Section 420 IPC, Section 302 IPC
    - Article 21, Article 14
    - Rule 11, Rule 36
    """
    
    # Common legal section patterns
    SECTION_PATTERNS = [
        r'Section\s+(\d+[A-Z]?(?:\s*\([a-z0-9]+\))?)',  # Section 420, Section 420A, Section 420(1)
        r'IPC\s+(\d+[A-Z]?)',  # IPC 420, IPC 302
        r'Section\s+(\d+[A-Z]?)\s+(?:of\s+)?(?:the\s+)?IPC',  # Section 420 of IPC
        r'Article\s+(\d+[A-Z]?)',  # Article 21, Article 14
        r'Rule\s+(\d+[A-Z]?)',  # Rule 11, Rule 36
        r'Clause\s+(\d+[A-Z]?)',  # Clause 5
        r'§\s*(\d+[A-Z]?)',  # § 420 (section symbol)
        r'Sec\.\s*(\d+[A-Z]?)',  # Sec. 420
    ]
    
    def __init__(self):
        self.compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.SECTION_PATTERNS]
    
    def extract_text_from_pdf(self, pdf_file_path: str) -> str:
        """Extract text content from PDF file"""
        try:
            with open(pdf_file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""
    
    def extract_text_from_pdf_bytes(self, pdf_bytes: bytes) -> str:
        """Extract text content from PDF bytes"""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error extracting text from PDF bytes: {e}")
            return ""
    
    def extract_sections(self, text: str) -> List[str]:
        """
        Extract all legal sections from text
        Returns list of unique sections in standardized format
        """
        sections = set()
        
        for pattern in self.compiled_patterns:
            matches = pattern.findall(text)
            for match in matches:
                # Standardize section format
                section_num = match.strip()
                sections.add(section_num)
        
        # Convert to sorted list for consistency
        return sorted(list(sections), key=lambda x: (int(re.search(r'\d+', x).group()), x))
    
    def extract_sections_from_pdf(self, pdf_file_path: str) -> List[str]:
        """Extract sections directly from PDF file"""
        text = self.extract_text_from_pdf(pdf_file_path)
        return self.extract_sections(text)
    
    def extract_sections_from_pdf_bytes(self, pdf_bytes: bytes) -> List[str]:
        """Extract sections directly from PDF bytes"""
        text = self.extract_text_from_pdf_bytes(pdf_bytes)
        return self.extract_sections(text)
    
    def format_sections_for_storage(self, sections: List[str]) -> str:
        """Format sections list as comma-separated string for database storage"""
        if not sections:
            return ""
        return ", ".join([f"Section {s}" for s in sections])


class ComplexityCalculator:
    """
    Calculate case complexity based on extracted sections and case details
    Uses P-MLQ rubric with enhanced analysis
    """
    
    @staticmethod
    def calculate_from_sections(sections: List[str], description: str = "") -> CaseComplexity:
        """
        Calculate complexity based on number of sections and case description
        
        P-MLQ Rubric:
        - 1-2 sections: SIMPLE (30 min)
        - 3-4 sections: MODERATE (60 min)
        - 5-7 sections: COMPLEX (120 min)
        - 8+ sections: HIGHLY_COMPLEX (180 min)
        
        Additional factors:
        - Serious crimes (murder, rape, terrorism) -> upgrade complexity
        - Multiple acts/laws involved -> upgrade complexity
        """
        num_sections = len(sections)
        
        # Base complexity from section count
        if num_sections == 0:
            base_complexity = CaseComplexity.SIMPLE
        elif num_sections <= 2:
            base_complexity = CaseComplexity.SIMPLE
        elif num_sections <= 4:
            base_complexity = CaseComplexity.MODERATE
        elif num_sections <= 7:
            base_complexity = CaseComplexity.COMPLEX
        else:
            base_complexity = CaseComplexity.HIGHLY_COMPLEX
        
        # Check for serious crime indicators in description
        serious_keywords = [
            'murder', 'homicide', 'rape', 'terrorism', 'kidnapping',
            'trafficking', 'organized crime', 'conspiracy', 'fraud',
            'corruption', 'money laundering', 'cybercrime'
        ]
        
        description_lower = description.lower()
        has_serious_crime = any(keyword in description_lower for keyword in serious_keywords)
        
        # Upgrade complexity if serious crime detected
        if has_serious_crime:
            if base_complexity == CaseComplexity.SIMPLE:
                return CaseComplexity.MODERATE
            elif base_complexity == CaseComplexity.MODERATE:
                return CaseComplexity.COMPLEX
            # COMPLEX and HIGHLY_COMPLEX remain unchanged
        
        return base_complexity
    
    @staticmethod
    def calculate_from_section_string(sections_str: str, description: str = "") -> CaseComplexity:
        """Calculate complexity from comma-separated section string"""
        if not sections_str:
            return CaseComplexity.SIMPLE
        
        sections = [s.strip() for s in sections_str.split(',') if s.strip()]
        return ComplexityCalculator.calculate_from_sections(sections, description)


class RAGAgent:
    """
    Main RAG Agent for legal document analysis
    Combines section extraction and complexity calculation
    """
    
    def __init__(self):
        self.extractor = LegalSectionExtractor()
        self.calculator = ComplexityCalculator()
    
    def analyze_pdf(self, pdf_file_path: str, description: str = "") -> Tuple[List[str], CaseComplexity, str]:
        """
        Analyze PDF document and return:
        - List of extracted sections
        - Calculated complexity
        - Formatted sections string for storage
        """
        # Extract sections
        sections = self.extractor.extract_sections_from_pdf(pdf_file_path)
        
        # Calculate complexity
        complexity = self.calculator.calculate_from_sections(sections, description)
        
        # Format for storage
        sections_str = self.extractor.format_sections_for_storage(sections)
        
        return sections, complexity, sections_str
    
    def analyze_pdf_bytes(self, pdf_bytes: bytes, description: str = "") -> Tuple[List[str], CaseComplexity, str]:
        """
        Analyze PDF from bytes and return:
        - List of extracted sections
        - Calculated complexity
        - Formatted sections string for storage
        """
        # Extract sections
        sections = self.extractor.extract_sections_from_pdf_bytes(pdf_bytes)
        
        # Calculate complexity
        complexity = self.calculator.calculate_from_sections(sections, description)
        
        # Format for storage
        sections_str = self.extractor.format_sections_for_storage(sections)
        
        return sections, complexity, sections_str
    
    def analyze_text(self, text: str, description: str = "") -> Tuple[List[str], CaseComplexity, str]:
        """
        Analyze text content and return:
        - List of extracted sections
        - Calculated complexity
        - Formatted sections string for storage
        """
        # Extract sections
        sections = self.extractor.extract_sections(text)
        
        # Calculate complexity
        complexity = self.calculator.calculate_from_sections(sections, description)
        
        # Format for storage
        sections_str = self.extractor.format_sections_for_storage(sections)
        
        return sections, complexity, sections_str

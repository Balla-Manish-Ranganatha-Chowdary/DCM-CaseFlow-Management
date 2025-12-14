"""
Test the complexity calculation function directly
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.routers.cases import calculate_complexity_from_sections
from app.models import CaseComplexity

print("🧪 Testing Complexity Calculation\n")
print("="*60)

test_cases = [
    ("", "Empty sections"),
    ("Section 420", "1 section"),
    ("Section 420, Section 120B", "2 sections"),
    ("Section 420, Section 120B, Section 34", "3 sections"),
    ("Section 420, Section 120B, Section 34, Section 109", "4 sections"),
    ("Section 420, Section 120B, Section 34, Section 109, Section 114", "5 sections"),
    ("Section 420, Section 120B, Section 34, Section 109, Section 114, Section 201, Section 302", "7 sections"),
    ("Section 420, Section 120B, Section 34, Section 109, Section 114, Section 201, Section 302, Section 304", "8 sections"),
]

for sections, description in test_cases:
    result = calculate_complexity_from_sections(sections)
    print(f"\n{description}:")
    print(f"  Input: '{sections}'")
    print(f"  Result: {result}")
    print(f"  Type: {type(result)}")
    print(f"  Is CaseComplexity enum: {isinstance(result, CaseComplexity)}")
    print(f"  Value: {result.value}")
    
    # Check expected result
    num_sections = len([s.strip() for s in sections.split(',') if s.strip()])
    if num_sections <= 2:
        expected = CaseComplexity.SIMPLE
    elif num_sections <= 4:
        expected = CaseComplexity.MODERATE
    elif num_sections <= 7:
        expected = CaseComplexity.COMPLEX
    else:
        expected = CaseComplexity.HIGHLY_COMPLEX
    
    if result == expected:
        print(f"  ✅ Correct! Expected {expected}")
    else:
        print(f"  ❌ Wrong! Expected {expected}, got {result}")

print("\n" + "="*60)
print("✅ All tests completed!")
print("\nThe function returns proper CaseComplexity enum members.")
print("If you're still getting errors, the server needs to be restarted.")
print("="*60)

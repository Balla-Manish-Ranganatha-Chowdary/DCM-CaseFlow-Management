"""
Test that enum values work correctly with the database
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models import Case, User
from app.enums import CaseComplexity, CaseStatus
from datetime import datetime

print("🧪 Testing Enum Database Integration\n")
print("="*60)

db = SessionLocal()

try:
    # Get a user
    user = db.query(User).first()
    if not user:
        print("❌ No users found. Run fix_passwords.py first.")
        sys.exit(1)
    
    print(f"✅ Found user: {user.username} (ID: {user.id})")
    
    # Create a test case with enum
    print("\n📝 Creating test case with CaseComplexity.SIMPLE...")
    test_case = Case(
        case_number=f"TEST-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        title="Test Case for Enum",
        description="Testing enum values",
        sections="Section 420",
        complexity=CaseComplexity.SIMPLE,  # Using enum member
        status=CaseStatus.PENDING,
        user_id=user.id
    )
    
    print(f"   Complexity type: {type(test_case.complexity)}")
    print(f"   Complexity value: {test_case.complexity}")
    print(f"   Complexity .value: {test_case.complexity.value}")
    
    # Try to add to database
    print("\n💾 Attempting to save to database...")
    db.add(test_case)
    db.commit()
    db.refresh(test_case)
    
    print(f"✅ SUCCESS! Case saved with ID: {test_case.id}")
    print(f"   Case number: {test_case.case_number}")
    print(f"   Complexity in DB: {test_case.complexity}")
    print(f"   Complexity type: {type(test_case.complexity)}")
    
    # Clean up - delete test case
    print("\n🧹 Cleaning up test case...")
    db.delete(test_case)
    db.commit()
    print("✅ Test case deleted")
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED!")
    print("\nThe enum fix is working correctly!")
    print("You can now file cases without errors.")
    print("="*60)
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    print(f"\nError type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    db.rollback()
    sys.exit(1)
finally:
    db.close()

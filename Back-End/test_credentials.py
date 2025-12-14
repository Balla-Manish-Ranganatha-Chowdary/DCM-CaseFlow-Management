"""
Test script to verify login credentials work
Run this after fix_passwords.py to confirm everything is working
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app.database import SessionLocal
    from app.models import User, Judge, Admin
    from app.auth import verify_password
except ImportError as e:
    print(f"❌ Error: {e}")
    print("Make sure virtual environment is activated and dependencies are installed")
    sys.exit(1)

def test_credentials():
    print("🧪 Testing Login Credentials\n")
    print("="*60)
    
    db = SessionLocal()
    all_passed = True
    
    try:
        # Test Users
        print("\n👤 Testing Users:")
        users = [
            ('rasesh@example.com', 'rasesh@2004'),
            ('samarth@example.com', 'samarth@2004'),
            ('bully@example.com', 'bully@2004')
        ]
        
        for email, password in users:
            user = db.query(User).filter(User.email == email).first()
            if not user:
                print(f"   ❌ {email} - User not found in database")
                all_passed = False
            elif verify_password(password, user.password):
                print(f"   ✅ {email} - Login works!")
            else:
                print(f"   ❌ {email} - Password verification failed")
                all_passed = False
        
        # Test Judges
        print("\n⚖️  Testing Judges:")
        judges = [
            ('manish@example.com', 'manish@2004'),
            ('vade@example.com', 'vade@2004'),
            ('venki@example.com', 'venki@2004')
        ]
        
        for email, password in judges:
            judge = db.query(Judge).filter(Judge.email == email).first()
            if not judge:
                print(f"   ❌ {email} - Judge not found in database")
                all_passed = False
            elif verify_password(password, judge.password):
                print(f"   ✅ {email} - Login works!")
            else:
                print(f"   ❌ {email} - Password verification failed")
                all_passed = False
        
        # Test Admins
        print("\n🔐 Testing Admins:")
        admins = [
            ('ruthvik@example.com', 'ruthvik@2004'),
            ('mahesh@example.com', 'mahesh@2004'),
            ('vimal@example.com', 'vimal@2004')
        ]
        
        for email, password in admins:
            admin = db.query(Admin).filter(Admin.email == email).first()
            if not admin:
                print(f"   ❌ {email} - Admin not found in database")
                all_passed = False
            elif verify_password(password, admin.password):
                print(f"   ✅ {email} - Login works!")
            else:
                print(f"   ❌ {email} - Password verification failed")
                all_passed = False
        
        print("\n" + "="*60)
        if all_passed:
            print("✅ ALL TESTS PASSED!")
            print("\n🚀 You can now login with these credentials")
            print("   Start backend: uvicorn main:app --reload")
            print("   Test at: http://127.0.0.1:8000/docs")
        else:
            print("❌ SOME TESTS FAILED!")
            print("\n🔧 Run this to fix:")
            print("   python fix_passwords.py")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_credentials()

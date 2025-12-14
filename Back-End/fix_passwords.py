"""
Script to fix password hashes in the database
Run this to ensure all predefined users can login

Usage:
    cd Back-End
    venv\Scripts\activate
    python fix_passwords.py
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("🔄 Loading modules...")
try:
    from app.database import SessionLocal, engine
    from app.models import User, Judge, Admin, Base
    from app.auth import get_password_hash, verify_password
    print("✅ Modules loaded successfully!")
except ImportError as e:
    print(f"❌ Error importing modules: {e}")
    print("\nMake sure you:")
    print("1. Activate virtual environment: venv\\Scripts\\activate")
    print("2. Install requirements: pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"❌ Database connection error: {e}")
    print("\nMake sure:")
    print("1. XAMPP MySQL is running")
    print("2. Database 'case_management' exists")
    print("3. Run: python create_database.py")
    sys.exit(1)

def fix_passwords():
    print("\n🔧 Fixing passwords in database...\n")
    
    # First, ensure tables exist
    try:
        print("📋 Creating tables if they don't exist...")
        Base.metadata.create_all(bind=engine)
        print("✅ Tables ready!\n")
    except Exception as e:
        print(f"⚠️  Warning: {e}\n")
    
    db = SessionLocal()
    
    try:
        # Fix Users
        print("👤 Updating Users...")
        users = [
            ('rasesh', 'rasesh@example.com', 'rasesh@2004'),
            ('samarth', 'samarth@example.com', 'samarth@2004'),
            ('bully', 'bully@example.com', 'bully@2004')
        ]
        
        for username, email, password in users:
            user = db.query(User).filter(User.email == email).first()
            new_hash = get_password_hash(password)
            
            if user:
                old_hash = user.password
                user.password = new_hash
                # Verify the new hash works
                if verify_password(password, new_hash):
                    print(f"   ✅ Updated {username} ({email}) - Password verified!")
                else:
                    print(f"   ⚠️  Updated {username} but verification failed")
            else:
                # Create if doesn't exist
                new_user = User(
                    username=username,
                    email=email,
                    password=new_hash
                )
                db.add(new_user)
                print(f"   ✅ Created {username} ({email})")
        
        # Fix Judges
        print("\n⚖️  Updating Judges...")
        judges = [
            ('manish', 'manish@example.com', 'manish@2004'),
            ('vade', 'vade@example.com', 'vade@2004'),
            ('venki', 'venki@example.com', 'venki@2004')
        ]
        
        for username, email, password in judges:
            judge = db.query(Judge).filter(Judge.email == email).first()
            new_hash = get_password_hash(password)
            
            if judge:
                judge.password = new_hash
                if verify_password(password, new_hash):
                    print(f"   ✅ Updated {username} ({email}) - Password verified!")
                else:
                    print(f"   ⚠️  Updated {username} but verification failed")
            else:
                # Create if doesn't exist
                new_judge = Judge(
                    username=username,
                    email=email,
                    password=new_hash
                )
                db.add(new_judge)
                print(f"   ✅ Created {username} ({email})")
        
        # Fix Admins
        print("\n🔐 Updating Admins...")
        admins = [
            ('ruthvik@example.com', 'ruthvik@2004'),
            ('mahesh@example.com', 'mahesh@2004'),
            ('vimal@example.com', 'vimal@2004')
        ]
        
        for email, password in admins:
            admin = db.query(Admin).filter(Admin.email == email).first()
            new_hash = get_password_hash(password)
            
            if admin:
                admin.password = new_hash
                if verify_password(password, new_hash):
                    print(f"   ✅ Updated {email.split('@')[0]} ({email}) - Password verified!")
                else:
                    print(f"   ⚠️  Updated {email.split('@')[0]} but verification failed")
            else:
                # Create if doesn't exist
                new_admin = Admin(
                    email=email,
                    password=new_hash
                )
                db.add(new_admin)
                print(f"   ✅ Created {email.split('@')[0]} ({email})")
        
        db.commit()
        print("\n" + "="*60)
        print("✅ All passwords updated successfully!")
        print("="*60)
        print("\n📋 Login Credentials:")
        print("\nUsers:")
        print("  • rasesh@example.com / rasesh@2004")
        print("  • samarth@example.com / samarth@2004")
        print("  • bully@example.com / bully@2004")
        print("\nJudges:")
        print("  • manish@example.com / manish@2004")
        print("  • vade@example.com / vade@2004")
        print("  • venki@example.com / venki@2004")
        print("\nAdmins:")
        print("  • ruthvik@example.com / ruthvik@2004")
        print("  • mahesh@example.com / mahesh@2004")
        print("  • vimal@example.com / vimal@2004")
        print("\n🚀 You can now login with these credentials!")
        print("\n💡 Test login at: http://127.0.0.1:8000/docs")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print(f"\nDetails: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    fix_passwords()

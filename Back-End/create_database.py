"""
Create the database if it doesn't exist
Run this before starting the application
"""
import pymysql
import sys

def create_database():
    print("🔧 Creating database...")
    print()
    
    # Database connection details
    host = "localhost"
    port = 3306
    user = "root"
    password = ""  # Change if you have a password
    database_name = "case_management"
    
    try:
        # Connect to MySQL server (without specifying database)
        print(f"📡 Connecting to MySQL at {host}:{port}...")
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password
        )
        
        cursor = connection.cursor()
        
        # Create database if it doesn't exist
        print(f"🗄️  Creating database '{database_name}'...")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database_name}")
        print(f"✅ Database '{database_name}' is ready!")
        
        # Use the database
        cursor.execute(f"USE {database_name}")
        
        # Check if tables exist
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        if tables:
            print(f"\n📋 Found {len(tables)} existing tables:")
            for table in tables:
                print(f"   • {table[0]}")
            print("\n✅ Database already initialized!")
        else:
            print("\n⚠️  Database is empty. Run database_schema.sql to create tables:")
            print("   Option 1: Use XAMPP phpMyAdmin")
            print("   Option 2: Run: mysql -u root -p < database_schema.sql")
        
        cursor.close()
        connection.close()
        
        print("\n" + "="*60)
        print("✅ Database setup complete!")
        print("="*60)
        print("\nYou can now:")
        print("1. Start the backend: uvicorn main:app --reload")
        print("2. Fix passwords if needed: python fix_passwords.py")
        
        return True
        
    except pymysql.err.OperationalError as e:
        print(f"\n❌ Connection Error: {e}")
        print("\nPlease check:")
        print("1. XAMPP MySQL is running")
        print("2. MySQL is accessible at localhost:3306")
        print("3. Username and password are correct")
        return False
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = create_database()
    sys.exit(0 if success else 1)

"""
Check the actual database enum definition for complexity column
"""
import pymysql
import sys

try:
    connection = pymysql.connect(
        host="localhost",
        port=3306,
        user="root",
        password="",
        database="case_management"
    )
    
    cursor = connection.cursor()
    
    # Check the complexity column definition
    cursor.execute("SHOW COLUMNS FROM cases WHERE Field='complexity'")
    result = cursor.fetchone()
    
    print("🔍 Database Enum Definition for 'complexity' column:")
    print("="*60)
    if result:
        print(f"Field: {result[0]}")
        print(f"Type: {result[1]}")
        print(f"Null: {result[2]}")
        print(f"Key: {result[3]}")
        print(f"Default: {result[4]}")
        print(f"Extra: {result[5]}")
    else:
        print("❌ Column not found!")
    
    print("\n" + "="*60)
    print("\n📋 Expected enum values in database:")
    print("   enum('simple','moderate','complex','highly_complex')")
    print("\n📋 Python enum members:")
    print("   CaseComplexity.SIMPLE (value: 'simple')")
    print("   CaseComplexity.MODERATE (value: 'moderate')")
    print("   CaseComplexity.COMPLEX (value: 'complex')")
    print("   CaseComplexity.HIGHLY_COMPLEX (value: 'highly_complex')")
    
    cursor.close()
    connection.close()
    
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)

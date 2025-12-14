"""Test if class actions backend is working"""
from app.database import engine
from sqlalchemy import inspect

# Check if tables exist
inspector = inspect(engine)
tables = inspector.get_table_names()

print("=== Database Tables ===")
print(f"All tables: {tables}")
print(f"\n✓ Has class_actions table: {'class_actions' in tables}")
print(f"✓ Has class_action_members table: {'class_action_members' in tables}")

# Test API endpoint
import requests

print("\n=== Testing Class Actions API ===")
try:
    response = requests.get("http://localhost:8000/api/class-actions/")
    print(f"GET /api/class-actions/ - Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Found {len(data)} class actions")
        if data:
            print(f"Sample: {data[0]}")
    else:
        print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
    print("Note: Make sure the backend server is running (python Back-End/main.py)")

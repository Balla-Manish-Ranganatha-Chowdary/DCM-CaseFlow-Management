"""
Setup Class Actions Tables in Database
Run this to add class action support to your existing database
"""
import mysql.connector
from app.config import settings

def setup_class_actions():
    try:
        # Connect to database
        conn = mysql.connector.connect(
            host=settings.DATABASE_HOST,
            user=settings.DATABASE_USER,
            password=settings.DATABASE_PASSWORD,
            database=settings.DATABASE_NAME
        )
        cursor = conn.cursor()
        
        print("🔧 Setting up Class Actions tables...")
        
        # Create class_actions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS class_actions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                case_number VARCHAR(50) UNIQUE NOT NULL,
                title VARCHAR(200) NOT NULL,
                description TEXT NOT NULL,
                sections TEXT,
                complexity ENUM('simple', 'moderate', 'complex', 'highly_complex') NOT NULL,
                status ENUM('pending', 'scheduled', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
                creator_id INT NOT NULL,
                judge_id INT,
                filed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                scheduled_date DATE,
                scheduled_time TIME,
                member_count INT DEFAULT 1,
                is_open BOOLEAN DEFAULT TRUE,
                judgment TEXT,
                judgment_date TIMESTAMP,
                closed_at TIMESTAMP,
                INDEX idx_case_number (case_number),
                INDEX idx_creator (creator_id),
                INDEX idx_status (status),
                INDEX idx_is_open (is_open),
                FOREIGN KEY (creator_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (judge_id) REFERENCES judges(id) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("✅ Created class_actions table")
        
        # Create class_action_members table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS class_action_members (
                id INT AUTO_INCREMENT PRIMARY KEY,
                class_action_id INT NOT NULL,
                user_id INT NOT NULL,
                document_path VARCHAR(500),
                document_filename VARCHAR(200),
                statement TEXT,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_class_action (class_action_id),
                INDEX idx_user (user_id),
                UNIQUE KEY unique_membership (class_action_id, user_id),
                FOREIGN KEY (class_action_id) REFERENCES class_actions(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("✅ Created class_action_members table")
        
        # Add indexes
        try:
            cursor.execute("CREATE INDEX idx_joined_at ON class_action_members(joined_at)")
            cursor.execute("CREATE INDEX idx_filed_at ON class_actions(filed_at)")
            print("✅ Added performance indexes")
        except:
            print("ℹ️  Indexes already exist")
        
        conn.commit()
        print("\n✅ Class Actions setup complete!")
        print("   You can now use the class actions feature")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nMake sure:")
        print("1. XAMPP MySQL is running")
        print("2. Database credentials in .env are correct")
        print("3. Main database tables exist (run setup_database.bat first)")

if __name__ == "__main__":
    setup_class_actions()

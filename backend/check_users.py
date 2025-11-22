#!/usr/bin/env python3
"""Quick script to check users table and create admin if needed."""

from database import get_db_cursor
from auth import get_password_hash

def main():
    conn, cursor = get_db_cursor()
    try:
        # Check if users table exists and what's in it
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
        
        print(f"Found {len(users)} users in database:")
        for user in users:
            print(f"  - {user['email']} (role: {user['role']})")
        
        if len(users) == 0:
            print("\n⚠️  No users found. Creating admin user...")
            
            # Generate password hash for 'admin123'
            password_hash = get_password_hash('admin123')
            
            # Insert admin user
            cursor.execute(
                """INSERT INTO users (name, email, password_hash, role)
                   VALUES (%s, %s, %s, %s) RETURNING *""",
                ('Admin User', 'admin@inventory.com', password_hash, 'ADMIN')
            )
            conn.commit()
            new_user = cursor.fetchone()
            
            print(f"✅ Admin user created: {new_user['email']}")
            print(f"   Login with:")
            print(f"   Email: admin@inventory.com")
            print(f"   Password: admin123")
        else:
            print("\n✅ Users exist. Try logging in with one of the emails above.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    main()


import sys
import os
import hashlib

# Add backend to path
sys.path.append('backend')
import database as db
import auth

def debug_admin():
    print("--- Debugging Admin Login ---")
    
    # 1. Check DB for admin user
    conn = db.get_db_connection()
    admin = conn.execute("SELECT * FROM users WHERE role='admin'").fetchone()
    conn.close()
    
    if not admin:
        print("CRITICAL: No admin user found in database!")
        return
        
    print(f"Admin User Found: ID={admin['id']}, Email={admin['email']}")
    print(f"Stored Hash: {admin['password']}")
    
    # 2. Check password
    test_password = "password123"
    calculated_hash = auth.hash_password(test_password)
    print(f"Calculated Hash ('{test_password}'): {calculated_hash}")
    
    if calculated_hash == admin['password']:
        print("✅ Password MATCHES stored hash.")
    else:
        print("❌ Password DOES NOT match stored hash.")
        
    # 3. Check login logic
    is_valid = auth.check_password(test_password, admin['password'])
    print(f"auth.check_password() result: {is_valid}")

    # 4. Critical: Check get_user_by_email
    print("\nTesting db.get_user_by_email('admin@medibook.com')...")
    user_obj = db.get_user_by_email('admin@medibook.com')
    if user_obj:
        print(f"✅ Success! Got user object: {user_obj.name} (Role: {user_obj.role})")
    else:
        print("❌ FAILED: get_user_by_email returned None!")

if __name__ == "__main__":
    debug_admin()


import sqlite3
import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))
import database as db

def check_orphans():
    conn = db.get_db_connection()
    try:
        # Check for doctors without doctor record
        print("Checking for orphaned doctors...")
        orphans = conn.execute("SELECT u.id, u.name, u.email FROM users u LEFT JOIN doctors d ON u.id = d.id WHERE u.role = 'doctor' AND d.id IS NULL").fetchall()
        
        if orphans:
            print(f"CRITICAL: Found {len(orphans)} orphaned doctor users!")
            for o in orphans:
                print(f" - ID: {o['id']}, Name: {o['name']}, Email: {o['email']}")
        else:
            print("No orphaned doctors found.")
            
        # Check for patients without patient record
        print("\nChecking for orphaned patients...")
        orphans_p = conn.execute("SELECT u.id, u.name, u.email FROM users u LEFT JOIN patients p ON u.id = p.id WHERE u.role = 'patient' AND p.id IS NULL").fetchall()
        
        if orphans_p:
            print(f"CRITICAL: Found {len(orphans_p)} orphaned patient users!")
            for o in orphans_p:
                print(f" - ID: {o['id']}, Name: {o['name']}, Email: {o['email']}")
        else:
            print("No orphaned patients found.")

    finally:
        conn.close()

if __name__ == "__main__":
    check_orphans()

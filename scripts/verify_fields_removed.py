import sqlite3

DB_NAME = "taller.db"

def verify():
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Get columns
        cursor.execute("PRAGMA table_info(maintenance)")
        columns_info = cursor.fetchall()
        columns = [col[1] for col in columns_info]
        
        print(f"Current columns: {columns}")
        
        removed = ['mit', 'principal', 'r100', 'manual', 'certificacion']
        failed = False
        for r in removed:
            if r in columns:
                print(f"FAIL: Column '{r}' STILL EXISTS!")
                failed = True
            else:
                print(f"OK: Column '{r}' is gone.")
                
        if not failed:
            print("SUCCESS: All legacy columns removed.")
        else:
            print("FAILURE: Some columns remain.")
            
        conn.close()
    except Exception as e:
        print(f"Verification error: {e}")

if __name__ == "__main__":
    verify()

import urllib.request
import urllib.parse
import sys
import http.cookiejar
import sqlite3

BASE_URL = "http://127.0.0.1:5000"
DB_NAME = "taller.db"

def test():
    print("Verification v8 (Saw Codes)...")
    
    # 1. Check DB directly for seeding (since we have local file access)
    print("Checking Database Seeding...")
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM sierras")
        count = cursor.fetchone()[0]
        print(f"Codes in DB: {count}")
        
        # Verify specific codes
        cursor.execute("SELECT count(*) FROM sierras WHERE codigo = 'I-001'")
        has_i001 = cursor.fetchone()[0]
        cursor.execute("SELECT count(*) FROM sierras WHERE codigo = 'D-999'")
        has_d999 = cursor.fetchone()[0]
        
        if count >= 1998 and has_i001 and has_d999:
            print("DB Seeding OK")
        else:
            print(f"DB Seeding FAIL (Count: {count})")
            
        conn.close()
    except Exception as e:
        print(f"DB Check Failed: {e}")
        # Note: If app is running, DB might be locked? SQLite usually allows read concurrent.
        
    # 2. Check Frontend for Datalist
    print("Checking Frontend Datalist...")
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    
    # Need to be logged in to see Index
    # Login as our user
    opener.open(f"{BASE_URL}/users", data=urllib.parse.urlencode({
        "nombres": "SawTester", "apellidos": "T", "cargo": "C", "area": "A"
    }).encode())
    # Assuming ID ... ? Just login via select. 
    # Try to select the user we just made. 
    # Or just select valid one.
    
    # Actually, we can just GET / (index) if we have the cookie.
    # But first we need the cookie.
    # Let's brute force login select 1 (always exists if verify script ran before).
    try: 
        opener.open(f"{BASE_URL}/login/select/1")
        content = opener.open(BASE_URL).read().decode('utf-8')
        
        if '<datalist id="lista-sierras">' in content and 'value="I-001"' in content:
            print("Frontend Datalist Found (OK)")
        else:
            print("Frontend Datalist NOT Found (FAIL)")
            
    except Exception as e:
        print(f"Frontend Check Fail: {e}")

    print("Verified.")

if __name__ == "__main__":
    test()

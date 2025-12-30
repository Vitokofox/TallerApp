import sqlite3
import os
from app import app, init_db, get_db

import sqlite3
import os
import time
from app import app, init_db, get_db

# Patch DB name for testing
TEST_DB = f'test_taller_{int(time.time())}.db'

import app as application
application.DB_NAME = TEST_DB

def run_verification():
    print("1. Initializing Database (Schema Creation)...")
    with app.app_context():
        init_db()
        
    print("2. Verifying Schema columns...")
    conn = sqlite3.connect(TEST_DB)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(maintenance)")
    columns = [info[1] for info in cursor.fetchall()]
    conn.close()
    
    required = ['maquina', 'afilado', 'tensionado', 'estelitado']
    missing = [col for col in required if col not in columns]
    
    if missing:
        print(f"FAILED: Missing columns: {missing}")
        return
    else:
        print("SUCCESS: All new columns present.")

    print("3. Testing Insertion via Flask Client...")
    with app.test_client() as client:
        # Mock session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['user_name'] = 'Test User'

        data = {
            'fecha': '2023-01-01',
            'responsable': 'Test User',
            'jornada': 'Mañana',
            'codigo': 'I-001',
            'proceso': 'Afilado',
            'maquina': 'MIT',
            'afilado': 'CA-200',
            'tensionado': 'R100',
            'estelitado': 'Si',
            'grieta': '0',
            'kerf': '3.2'
        }
        
        response = client.post('/add', data=data, follow_redirects=True)
        if response.status_code != 200:
             print(f"FAILED: POST error {response.status_code}")
             
        # Check DB content
        conn = sqlite3.connect(TEST_DB)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM maintenance WHERE codigo='I-001'")
        row = cursor.fetchone()
        conn.close()
        
        if row:
            if row['maquina'] == 'MIT' and row['afilado'] == 'CA-200' and row['tensionado'] == 'R100' and row['estelitado'] == 'Si':
                print("SUCCESS: Data inserted and retrieved correctly.")
            else:
                print("FAILED: Data mismatch.")
                print(dict(row))
        else:
            print("FAILED: No row found.")

    # Clean up
    # Clean up
    # if os.path.exists(TEST_DB):
    #     try:
    #         os.remove(TEST_DB)
    #         print("Test DB removed.")
    #     except Exception:
    #         print("Warning: Could not remove Test DB (locked).")

if __name__ == '__main__':
    run_verification()

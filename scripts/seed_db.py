import sqlite3
import os

DB_NAME = "taller.db"

def seed():
    print("Connecting to DB...")
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    print("Creating table sierras...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sierras (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL UNIQUE
        )
    ''')
    
    cursor.execute("SELECT count(*) FROM sierras")
    count = cursor.fetchone()[0]
    print(f"Current count: {count}")
    
    if count == 0:
        print("Seeding sierras database...")
        codes = []
        # Generate I-001 to I-999
        for i in range(1, 1000):
            codes.append((f"I-{i:03d}",))
        # Generate D-001 to D-999
        for i in range(1, 1000):
            codes.append((f"D-{i:03d}",))
        
        cursor.executemany("INSERT INTO sierras (codigo) VALUES (?)", codes)
        conn.commit()
        print(f"Seeded {len(codes)} codes.")
    else:
        print("Table already populated.")
        
    conn.close()

if __name__ == "__main__":
    seed()

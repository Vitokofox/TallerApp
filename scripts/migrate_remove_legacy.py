import sqlite3
import shutil
import os

DB_NAME = "taller.db"
BACKUP_NAME = "taller.db.bak_legacy_removal"

def migrate():
    # 1. Backup
    if os.path.exists(DB_NAME):
        print(f"Backing up {DB_NAME} to {BACKUP_NAME}...")
        shutil.copy2(DB_NAME, BACKUP_NAME)
    else:
        print("Database not found!")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        print("Starting migration...")
        
        # 2. Rename old table
        cursor.execute("ALTER TABLE maintenance RENAME TO maintenance_old")
        
        # 3. Create new table WITHOUT legacy columns
        # Keeping: id, fecha, responsable, jornada, codigo, centro, proceso, maquina, afilado, tensionado, estelitado, grieta, kerf, observacion
        # Removing: mit, principal, r100, manual, certificacion
        cursor.execute('''
            CREATE TABLE maintenance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT NOT NULL,
                responsable TEXT NOT NULL,
                jornada TEXT,
                codigo TEXT NOT NULL,
                centro TEXT,
                proceso TEXT NOT NULL,
                maquina TEXT,
                afilado TEXT,
                tensionado TEXT,
                estelitado TEXT,
                grieta REAL,
                kerf REAL,
                observacion TEXT
            )
        ''')
        
        # 4. Copy data
        # Mapping columns explicitly
        print("Copying data...")
        cursor.execute('''
            INSERT INTO maintenance (id, fecha, responsable, jornada, codigo, centro, proceso, maquina, afilado, tensionado, estelitado, grieta, kerf, observacion)
            SELECT id, fecha, responsable, jornada, codigo, centro, proceso, maquina, afilado, tensionado, estelitado, grieta, kerf, observacion
            FROM maintenance_old
        ''')
        
        # 5. Drop old table
        print("Dropping old table...")
        cursor.execute("DROP TABLE maintenance_old")
        
        conn.commit()
        print("Migration successful! Legacy columns removed.")
        
    except Exception as e:
        print(f"Migration failed: {e}")
        conn.rollback()
        print("Restoring backup...")
        shutil.copy2(BACKUP_NAME, DB_NAME)
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()

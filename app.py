import os
import sqlite3
import csv
from datetime import datetime, timedelta
from flask import Flask, render_template, request, send_file, redirect, url_for, session, g, flash
import sys

# ==========================================
# Configuración Inicial
# ==========================================

app = Flask(__name__)
# Clave secreta cambiada para invalidar sesiones persistentes antiguas
app.secret_key = 'TALLER_APP_KEY_V2_NO_PERSISTENCE' 
# Asegurar que la sesión sea solo de navegador (se borra al cerrar)
app.start_cookie_secure = False # False para entorno Localhost

# Determinar la ruta de la Base de Datos (soporte para ejecutable PyInstaller)
if getattr(sys, 'frozen', False):
    # En PyInstaller, sys.executable es la ruta al .exe
    # Queremos que la DB esté en la misma carpeta que el ejecutable
    DB_NAME = os.path.join(os.path.dirname(sys.executable), "taller.db")
else:
    # En desarrollo, la DB está en el directorio actual
    DB_NAME = "taller.db"

# ==========================================
# Lógica de Base de Datos
# ==========================================

def get_db():
    """Establece conexión con la base de datos SQLite."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def build_filter_query(request_args):
    """
    Construye la cláusula WHERE y los parámetros SQL basados en los argumentos de la solicitud.
    Retorna: (sql_where_clause, params_list)
    """
    conditions = []
    params = []
    
    start_date = request_args.get('start_date')
    end_date = request_args.get('end_date')
    responsable = request_args.get('responsable')
    centro = request_args.get('centro')
    codigo = request_args.get('codigo')
    
    if start_date:
        conditions.append("fecha >= ?")
        params.append(start_date)
    
    if end_date:
        conditions.append("fecha <= ?")
        params.append(end_date)
        
    if responsable and responsable.strip():
        conditions.append("responsable LIKE ?")
        params.append(f"%{responsable.strip()}%")
        
    if centro and centro.strip():
        conditions.append("centro LIKE ?")
        params.append(f"%{centro.strip()}%")
        
    if codigo and codigo.strip():
        conditions.append("codigo LIKE ?")
        params.append(f"%{codigo.strip()}%")
        
    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)
        
    return where_clause, params


def init_db():
    """Inicializa la estructura de la base de datos si no existe."""
    conn = None
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        # Tabla: Mantenciones
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS maintenance (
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

        # Migración: Agregar columnas nuevas si no existen (para bases de datos existentes)
        try:
            cursor.execute("SELECT maquina FROM maintenance LIMIT 1")
        except sqlite3.OperationalError:
            print("Migrando base de datos: Agregando nuevas columnas...")
            try:
                cursor.execute("ALTER TABLE maintenance ADD COLUMN maquina TEXT")
                cursor.execute("ALTER TABLE maintenance ADD COLUMN afilado TEXT")
                cursor.execute("ALTER TABLE maintenance ADD COLUMN tensionado TEXT")
                cursor.execute("ALTER TABLE maintenance ADD COLUMN estelitado TEXT")
            except Exception as e:
                print(f"Error de migración (puede ser parcial): {e}")
        

        # Tabla: Usuarios
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombres TEXT NOT NULL,
                apellidos TEXT NOT NULL,
                cargo TEXT,
                area TEXT
            )
        ''')
        
        # Tabla: Sierras (Autocompletado)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sierras (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT NOT NULL UNIQUE
            )
        ''')
        
        # Poblar Sierras si está vacía
        cursor.execute("SELECT count(*) FROM sierras")
        if cursor.fetchone()[0] == 0:
            print("Poblando base de datos de sierras...")
            codes = []
            # Generar códigos I-001 a I-999
            for i in range(1, 1000):
                codes.append((f"I-{i:03d}",))
            # Generar códigos D-001 a D-999
            for i in range(1, 1000):
                codes.append((f"D-{i:03d}",))
            
            cursor.executemany("INSERT INTO sierras (codigo) VALUES (?)", codes)
            print(f"Poblados {len(codes)} códigos.")
        
        conn.commit()
    except Exception as e:
        print(f"Error de inicialización de base de datos: {e}")
    finally:
        if conn:
            conn.close()

# ==========================================
# Middleware de Autenticación
# ==========================================

@app.before_request
def check_session():
    """Verifica si el usuario está logueado antes de cada petición."""
    g.user = None
    if 'user_id' in session:
        # Forzar sesión temporal
        session.permanent = False
        g.user = session.get('user_name')

    # Permitir recursos estáticos y páginas de login sin autenticación
    if request.endpoint in ['static', 'login', 'create_user', 'select_user']:
        return

    # Redirigir a login si no está autenticado
    if not g.user:
        return redirect(url_for('login'))

# ==========================================
# Rutas: Autenticación y Usuarios
# ==========================================

@app.route('/login')
def login():
    """Muestra la pantalla de selección de usuario."""
    # Si ya está logueado, ir al inicio
    if g.user:
        return redirect(url_for('index'))
        
    users = []
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users ORDER BY nombres")
            users = cursor.fetchall()
            
        # Si no existen usuarios, redirigir a creación
        if not users:
            return redirect(url_for('create_user'))
            
    except Exception as e:
        print(e)
        
    return render_template('login.html', users=users)

@app.route('/login/select/<int:user_id>')
def select_user(user_id):
    """Loguea al usuario seleccionado por ID."""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            user = cursor.fetchone()
            if user:
                session['user_id'] = user['id']
                session['user_name'] = f"{user['nombres']} {user['apellidos']}"
                # La sesión es aceptable como temporal (se borra al cerrar navegador)
                return redirect(url_for('index'))
    except Exception as e:
        print(e)
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    """Cierra la sesión del usuario."""
    session.clear()
    return redirect(url_for('login'))

@app.route('/users', methods=['GET', 'POST'])
def create_user():
    """Maneja la creación y listado de usuarios."""
    if request.method == 'POST':
        nombres = request.form.get('nombres')
        apellidos = request.form.get('apellidos')
        cargo = request.form.get('cargo')
        area = request.form.get('area')
        
        try:
            with get_db() as conn:
                # Verificar duplicados (aproximación insensible a mayúsculas)
                existing = conn.execute(
                    "SELECT id FROM users WHERE lower(nombres) = ? AND lower(apellidos) = ?", 
                    (nombres.lower().strip(), apellidos.lower().strip())
                ).fetchone()
                
                if existing:
                    return f"Error: El usuario {nombres} {apellidos} ya existe."
                
                conn.execute("INSERT INTO users (nombres, apellidos, cargo, area) VALUES (?, ?, ?, ?)",
                            (nombres, apellidos, cargo, area))
                conn.commit()
            
            # Si viene del login (sin usuario logueado), verificar si debemos autologuear o volver
            if not g.user:
                return redirect(url_for('login'))
            return redirect(url_for('create_user')) # Recargar para mostrar lista o mensaje
            
        except Exception as e:
            return f"Error: {e}"

    # GET: Mostrar lista y formulario
    users = []
    with get_db() as conn:
        users = conn.execute("SELECT * FROM users ORDER BY id DESC").fetchall()
    return render_template('users.html', users=users)

@app.route('/users/delete/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    """Elimina un usuario del sistema."""
    # Descomentar si se requiere validación de sesión para borrar
    # if not g.user:
    #    return redirect(url_for('login'))
        
    try:
        with get_db() as conn:
            conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
    except Exception as e:
        print(f"Error eliminando usuario: {e}")
        
    # Redirección inteligente: si venía del login, volver al login
    if request.referrer and 'login' in request.referrer:
        return redirect(url_for('login'))
        
    return redirect(url_for('create_user'))

# ==========================================
# Rutas: Principal y Operaciones
# ==========================================

@app.route('/')
def index():
    """Página principal con el formulario de ingreso."""
    sierras = []
    try:
        with get_db() as conn:
            # Obtener todos los códigos para la lista de sugerencias (datalist)
            sierras = conn.execute("SELECT codigo FROM sierras ORDER BY codigo").fetchall()
    except Exception as e:
        print(f"Error obteniendo sierras: {e}")
        
    return render_template('index.html', sierras=sierras)

@app.route('/add', methods=['POST'])
def add_record():
    """Procesa el formulario para agregar un nuevo registro de mantenimiento."""
    try:
        fecha = request.form.get('fecha')
        # Responsable tomado de la sesión
        responsable = session.get('user_name', 'Desconocido')
        jornada = request.form.get('jornada')
        codigo = request.form.get('codigo')
        centro = request.form.get('centro')
        proceso = request.form.get('proceso') 
        
        maquina = request.form.get('maquina')
        afilado = request.form.get('afilado')
        tensionado = request.form.get('tensionado')
        estelitado = request.form.get('estelitado')

        grieta = request.form.get('grieta', 0)
        kerf = request.form.get('kerf', 0)
        observacion = request.form.get('observacion')

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO maintenance (fecha, responsable, jornada, codigo, centro, proceso, maquina, afilado, tensionado, estelitado, grieta, kerf, observacion)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (fecha, responsable, jornada, codigo, centro, proceso, maquina, afilado, tensionado, estelitado, grieta, kerf, observacion))
            conn.commit()
            
            # Commit adicional redundante removido
            
        flash('Registro guardado exitosamente.', 'success')
        return redirect(url_for('index'))
    except Exception as e:
        flash(f"Error al guardar: {e}", 'error')
        return redirect(url_for('index'))

@app.route('/view')
def view_records():
    """Muestra la lista de registros con filtros."""
    rows = []
    # Datos para listas desplegables
    users = []
    sierras = []
    
    try:
        with get_db() as conn:
            # 1. Obtener datos para filtros
            users = conn.execute("SELECT DISTINCT nombres || ' ' || apellidos as full_name FROM users ORDER BY full_name").fetchall()
            sierras = conn.execute("SELECT codigo FROM sierras ORDER BY codigo").fetchall()
            
            # 2. Construir Consulta
            where_clause, params = build_filter_query(request.args)
            query = f"SELECT * FROM maintenance {where_clause} ORDER BY fecha DESC, id DESC"
            
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
    except Exception as e:
        print(f"Error obteniendo registros: {e}")
        
    return render_template('records.html', rows=rows, users=users, sierras=sierras)

@app.route('/export')
def export_csv():
    """Exporta los registros filtrados a formato CSV."""
    try:
        with get_db() as conn:
            where_clause, params = build_filter_query(request.args)
            query = f"SELECT * FROM maintenance {where_clause}"
            
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            names = [description[0] for description in cursor.description]
            
        filename = f"mantenciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join(os.getcwd(), filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(names)
            writer.writerows(rows)
            
        return send_file(filepath, as_attachment=True, download_name=filename)
    except Exception as e:
        return f"Error exportando: {e}", 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)

import os
import sys
import threading
import webbrowser
import logging
import traceback
import pystray
from PIL import Image, ImageDraw
from app import app, init_db

# ==========================================
# Configuración inicial de Logging
# ==========================================
# Configurar Logging a archivo para depurar errores en modo portable
logging.basicConfig(filename='app_error.log', level=logging.ERROR, 
                    format='%(asctime)s %(levelname)s: %(message)s')

# ==========================================
# 1. Configuración de Rutas para PyInstaller
# ==========================================
def resource_path(relative_path):
    """ 
    Obtiene la ruta absoluta de recursos, funciona tanto para desarrollo como para PyInstaller.
    PyInstaller descomprime archivos temporales en sys._MEIPASS.
    """
    try:
        # PyInstaller crea una carpeta temporal en _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

# ==========================================
# 2. Hilo de Servidor Web (Flask)
# ==========================================
def run_flask_app():
    """Ejecuta la aplicación Flask en segundo plano."""
    try:
        # Configurar rutas de Flask si estamos "frozen" (ejecutable)
        if getattr(sys, 'frozen', False):
            template_folder = resource_path('templates')
            static_folder = resource_path('static')
            app.template_folder = template_folder
            app.static_folder = static_folder
            logging.error(f"Configured paths: Templates={template_folder}, Static={static_folder}")

        # Desactivar reloader para evitar problemas con hilos y PyInstaller
        # El reloader de Flask intenta reiniciar el proceso, lo cual falla en un hilo secundario
        app.run(port=5000, use_reloader=False)
    except Exception as e:
        logging.error(f"Error iniciando Flask: {e}")
        logging.error(traceback.format_exc())

# ==========================================
# 3. Funciones de Bandeja del Sistema (Tray)
# ==========================================
def on_open(icon, item):
    """Abre el navegador predeterminado en la dirección de la app."""
    webbrowser.open("http://127.0.0.1:5000")

def on_quit(icon, item):
    """Detiene el icono y fuerza la salida de la aplicación."""
    icon.stop()
    os._exit(0)  # Forzar salida limpia ya que hay hilos ejecutándose

def create_image():
    """Genera un icono simple por código si no existe un archivo de imagen."""
    width = 64
    height = 64
    color1 = "blue"
    color2 = "white"
    image = Image.new('RGB', (width, height), color1)
    dc = ImageDraw.Draw(image)
    dc.rectangle((width // 2, 0, width, height // 2), fill=color2)
    return image

# ==========================================
# 4. Punto de Entrada Principal
# ==========================================
if __name__ == '__main__':
    try:
        # Inicializar base de datos
        init_db()

        # Iniciar Flask en otro hilo para no bloquear la GUI del Tray
        flask_thread = threading.Thread(target=run_flask_app)
        flask_thread.daemon = True # El hilo muere si el principal muere (aunque usamos os._exit)
        flask_thread.start()

        # Abrir navegador automáticamente al iniciar para mejor experiencia de usuario
        webbrowser.open("http://127.0.0.1:5000")

        # Configurar icono y menú
        # Intentar cargar icono personalizado si existe, sino crear uno genérico
        icon_path = resource_path("static/icon.png") 
        if os.path.exists(icon_path):
            image = Image.open(icon_path)
        else:
            image = create_image()

        # Crear menú contextual
        menu = pystray.Menu(
            pystray.MenuItem("Abrir TallerApp", on_open, default=True),
            pystray.MenuItem("Salir", on_quit)
        )

        icon = pystray.Icon("TallerApp", image, "Mantenimiento Taller", menu)
        
        print("Aplicación iniciada en segundo plano. Busque el icono en la bandeja del sistema.")
        icon.run() # Bloquea el hilo principal hasta que se detiene
    except Exception as e:
        logging.error(f"Error Crítico en Main: {e}")
        logging.error(traceback.format_exc())

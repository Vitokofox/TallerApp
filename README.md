# TallerApp - Sistema de Gestión de Mantenimiento

Este proyecto es una aplicación de escritorio y web para la gestión de registros de mantenimiento de sierras y equipos en el taller. Funciona como una aplicación web local (Flask) y puede ejecutarse minimizada en la bandeja del sistema (System Tray).

## Estructura del Proyecto

*   **app.py**: Lógica principal de la aplicación Web (Backend Flask).
*   **run_tray.py**: Punto de entrada para la aplicación de escritorio. Inicia el servidor en segundo plano y muestra un icono en la bandeja del sistema.
*   **templates/**: Archivos HTML para la interfaz de usuario.
*   **static/**: Recursos estáticos (CSS, JS, imágenes).
*   **scripts/**: Scripts de utilidad para migración de datos, verificación y poblado inicial de la base de datos.
*   **backups/**: Copias de seguridad de la base de datos y archivos de configuración antiguos.
*   **TallerApp.spec**: Archivo de configuración para generar el ejecutable portable con PyInstaller.

## Requisitos Previos

*   Python 3.8 o superior.
*   Entorno virtual (recomendado).

## Instalación

1.  **Crear un entorno virtual**:
    ```bash
    python -m venv venv
    ```

2.  **Activar el entorno virtual**:
    *   En Windows:
        ```bash
        venv\Scripts\activate
        ```
    *   En macOS/Linux:
        ```bash
        source venv/bin/activate
        ```

3.  **Instalar dependencias**:
    ```bash
    pip install -r requirements.txt
    ```

## Ejecución

### Modo Desarrollo (Web)
Para ejecutar solo el servidor web y ver los logs en consola:
```bash
python app.py
```
La aplicación estará disponible en `http://127.0.0.1:5000`.

### Modo Escritorio (Tray App)
Para ejecutar la aplicación como se usaría en producción (en segundo plano con icono en la barra de tareas):
```bash
python run_tray.py
```
Esto abrirá automáticamente el navegador y mostrará el icono en la bandeja del sistema.

## Generación de Ejecutable

Para crear un archivo `.exe` portable que no requiera instalación de Python en el equipo destino:

1.  Asegúrese de tener `pyinstaller` instalado (incluido en `requirements.txt`).
2.  Ejecute el siguiente comando:
    ```bash
    pyinstaller TallerApp.spec
    ```
3.  El ejecutable se generará en la carpeta `dist/TallerApp`.

## Base de Datos

La base de datos SQLite se crea automáticamente como `taller.db` en el directorio raíz al iniciar la aplicación por primera vez.

## Scripts de Utilidad

En la carpeta `scripts/` encontrará herramientas útiles:
*   `seed_db.py`: Para poblar la base de datos con datos de prueba o iniciales.
*   `migrate_remove_legacy.py`: Para limpiar columnas antiguas de la base de datos si es necesario.

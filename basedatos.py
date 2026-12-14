# basedatos.py
import sqlite3
import os
import hashlib
import sys

# ---------- DETECCIÓN DE ENTORNO ----------
# Si estamos dentro de un EXE (PyInstaller), usar la carpeta del .exe.
# Si estamos en Python normal, usar la carpeta del proyecto.
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CARPETA_DATOS = os.path.join(BASE_DIR, "datos")
RUTA_DB = os.path.join(CARPETA_DATOS, "despacho.db")


def conectar():
    os.makedirs(CARPETA_DATOS, exist_ok=True)
    conn = sqlite3.connect(RUTA_DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hashear(clave):
    return hashlib.sha256(clave.encode()).hexdigest()


def crear_tablas():
    conn = conectar()
    c = conn.cursor()

    # Usuarios
    c.execute('''CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        usuario TEXT UNIQUE NOT NULL,
        clave TEXT NOT NULL,
        rol TEXT DEFAULT 'abogado',
        activo INTEGER DEFAULT 1,
        ultimo_acceso TEXT)''')

    # Clientes
    c.execute('''CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        dni TEXT,
        telefono TEXT,
        email TEXT,
        direccion TEXT,
        fecha_registro DATE DEFAULT (DATE('now')))''')

    # Expedientes
    c.execute('''CREATE TABLE IF NOT EXISTS expedientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        numero TEXT UNIQUE,
        cliente_id INTEGER NOT NULL,
        materia TEXT,
        juzgado TEXT,
        estado TEXT DEFAULT 'En trámite',
        fecha_inicio DATE,
        descripcion TEXT,
        FOREIGN KEY (cliente_id) REFERENCES clientes(id))''')

    # Seguimiento
    c.execute('''CREATE TABLE IF NOT EXISTS seguimiento (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        expediente_id INTEGER NOT NULL,
        fecha DATE,
        actuacion TEXT,
        responsable TEXT,
        FOREIGN KEY (expediente_id) REFERENCES expedientes(id) ON DELETE CASCADE)''')

    # Audiencias
    c.execute('''CREATE TABLE IF NOT EXISTS audiencias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        expediente_id INTEGER NOT NULL,
        fecha DATE NOT NULL,
        hora TEXT,
        tipo TEXT,
        lugar TEXT,
        FOREIGN KEY (expediente_id) REFERENCES expedientes(id) ON DELETE CASCADE)''')

    # Documentos
    c.execute('''CREATE TABLE IF NOT EXISTS documentos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        expediente_id INTEGER,
        nombre TEXT,
        tipo TEXT,
        ruta_archivo TEXT,
        fecha DATE DEFAULT (DATE('now')),
        FOREIGN KEY (expediente_id) REFERENCES expedientes(id) ON DELETE SET NULL)''')

    # Honorarios
    c.execute('''CREATE TABLE IF NOT EXISTS honorarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        expediente_id INTEGER NOT NULL,
        concepto TEXT,
        monto REAL NOT NULL,
        fecha DATE,
        estado TEXT DEFAULT 'Pendiente',
        FOREIGN KEY (expediente_id) REFERENCES expedientes(id) ON DELETE CASCADE)''')

    # Gastos
    c.execute('''CREATE TABLE IF NOT EXISTS gastos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        concepto TEXT NOT NULL,
        categoria TEXT,
        monto REAL NOT NULL,
        fecha DATE DEFAULT (DATE('now')),
        expediente_id INTEGER,
        FOREIGN KEY (expediente_id) REFERENCES expedientes(id) ON DELETE SET NULL)''')

    # Vencimientos
    c.execute('''CREATE TABLE IF NOT EXISTS vencimientos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        expediente_id INTEGER,
        descripcion TEXT NOT NULL,
        fecha_limite DATE NOT NULL,
        prioridad TEXT DEFAULT 'Media',
        completado INTEGER DEFAULT 0,
        FOREIGN KEY (expediente_id) REFERENCES expedientes(id) ON DELETE CASCADE)''')

    # Configuración
    c.execute('''CREATE TABLE IF NOT EXISTS configuracion (
        clave TEXT PRIMARY KEY,
        valor TEXT)''')

    c.execute('''INSERT OR IGNORE INTO configuracion (clave, valor) VALUES
        ('nombre_despacho', 'Despacho Jurídico'),
        ('abogado_principal', ''),
        ('ruc', ''),
        ('direccion', ''),
        ('telefono', ''),
        ('email', ''),
        ('moneda', 'S/')''')

    conn.commit()
    conn.close()


def crear_admin_por_defecto():
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM usuarios")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO usuarios (nombre, usuario, clave, rol) VALUES (?,?,?,?)",
                  ("Administrador", "admin", hashear("admin"), "admin"))
        conn.commit()
    conn.close()


def obtener_config():
    conn = conectar()
    cfg = {r["clave"]: r["valor"] for r in conn.execute("SELECT clave, valor FROM configuracion")}
    conn.close()
    return cfg


def guardar_config(clave, valor):
    conn = conectar()
    conn.execute("INSERT OR REPLACE INTO configuracion (clave, valor) VALUES (?,?)", (clave, valor))
    conn.commit()
    conn.close()


# ---------- FUNCIONES PARA LOS MÓDULOS DE ARCHIVOS ----------
def carpeta_documentos():
    """Devuelve la ruta absoluta a la carpeta donde se guardan los documentos adjuntos."""
    ruta = os.path.join(CARPETA_DATOS, "documentos")
    os.makedirs(ruta, exist_ok=True)
    return ruta


if __name__ == "__main__":
    crear_tablas()
    crear_admin_por_defecto()
    print(f"Base de datos lista en: {RUTA_DB}")
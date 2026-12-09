"""Acceso a datos desacoplado.

Toda la persistencia pasa por la clase BaseDatos. Para migrar a PostgreSQL/MySQL
basta con reemplazar esta clase (conexion, placeholders y AUTOINCREMENT); los
repositorios solo usan consultas parametrizadas con `?`.
"""
import sqlite3
from contextlib import contextmanager


class BaseDatos:
    ESQUEMA = """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        correo TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        telefono TEXT,
        direccion TEXT,
        rol TEXT NOT NULL DEFAULT 'Cliente',
        creado TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        descripcion TEXT,
        precio INTEGER NOT NULL,
        tallas TEXT NOT NULL,
        colores TEXT NOT NULL,
        imagen TEXT DEFAULT '',
        activo INTEGER NOT NULL DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS carrito_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        token TEXT NOT NULL,
        producto_id INTEGER NOT NULL,
        talla TEXT NOT NULL,
        color TEXT NOT NULL,
        cantidad INTEGER NOT NULL,
        vista_frente TEXT,
        vista_espalda TEXT,
        diseno_json TEXT,
        creado TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    CREATE INDEX IF NOT EXISTS idx_carrito_token ON carrito_items(token);
    CREATE TABLE IF NOT EXISTS ordenes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        referencia TEXT NOT NULL UNIQUE,
        usuario_id INTEGER NOT NULL,
        nombre_cliente TEXT,
        correo_cliente TEXT,
        telefono TEXT,
        localidad TEXT NOT NULL,
        direccion_envio TEXT NOT NULL,
        subtotal INTEGER NOT NULL,
        flete INTEGER NOT NULL,
        total INTEGER NOT NULL,
        estado_pago TEXT NOT NULL DEFAULT 'pendiente',
        estado_produccion TEXT NOT NULL DEFAULT 'Pendiente',
        wompi_transaction_id TEXT,
        creado TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
    );
    CREATE TABLE IF NOT EXISTS items_orden (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        orden_id INTEGER NOT NULL,
        producto_id INTEGER,
        nombre_producto TEXT NOT NULL,
        talla TEXT NOT NULL,
        color TEXT NOT NULL,
        cantidad INTEGER NOT NULL,
        precio_unitario INTEGER NOT NULL,
        vista_frente TEXT,
        vista_espalda TEXT,
        diseno_json TEXT,
        FOREIGN KEY (orden_id) REFERENCES ordenes(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS logs_auditoria (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER,
        accion TEXT NOT NULL,
        detalle TEXT,
        ip TEXT,
        creado TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """

    def __init__(self, ruta="hoodies.db"):
        self.ruta = ruta

    @contextmanager
    def conexion(self):
        """Conexion con commit/rollback automatico y filas tipo diccionario."""
        con = sqlite3.connect(self.ruta)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        try:
            yield con
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def inicializar(self):
        with self.conexion() as con:
            con.executescript(self.ESQUEMA)

    def ejecutar(self, sql, params=()):
        """INSERT/UPDATE/DELETE parametrizado. Devuelve el id insertado."""
        with self.conexion() as con:
            return con.execute(sql, params).lastrowid

    def consultar(self, sql, params=()):
        with self.conexion() as con:
            return [dict(f) for f in con.execute(sql, params).fetchall()]

    def consultar_uno(self, sql, params=()):
        filas = self.consultar(sql, params)
        return filas[0] if filas else None

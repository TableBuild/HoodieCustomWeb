"""Modelo Producto (hoodie base) y su repositorio."""
import json
import re
from dataclasses import dataclass, field

COLORES_DEFAULT = [
    {"nombre": "Negro", "hex": "#1c1c1e"}, {"nombre": "Blanco", "hex": "#f4f4f2"},
    {"nombre": "Gris", "hex": "#8d8f94"}, {"nombre": "Azul Marino", "hex": "#1f2d4d"},
    {"nombre": "Rojo", "hex": "#b3262e"}, {"nombre": "Verde", "hex": "#2f5d46"},
]
TALLAS_VALIDAS = ("XS", "S", "M", "L", "XL", "XXL")
_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


@dataclass
class Producto:
    id: int
    nombre: str
    descripcion: str
    precio: int
    tallas: list = field(default_factory=list)
    colores: list = field(default_factory=list)
    imagen: str = ""
    activo: int = 1

    @classmethod
    def desde_fila(cls, f):
        if not f:
            return None
        return cls(f["id"], f["nombre"], f["descripcion"] or "", f["precio"],
                   json.loads(f["tallas"]), json.loads(f["colores"]),
                   f["imagen"] or "", f["activo"])

    def nombres_colores(self):
        return [c["nombre"] for c in self.colores]

    def colores_texto(self):
        return ", ".join(f"{c['nombre']}:{c['hex']}" for c in self.colores)

    @staticmethod
    def parsear_colores(texto):
        """'Negro:#111111, Blanco:#ffffff' -> [{'nombre','hex'}]"""
        colores = []
        for parte in (texto or "").split(","):
            if ":" not in parte:
                continue
            nombre, hexa = [p.strip() for p in parte.split(":", 1)]
            if nombre and _HEX.match(hexa):
                colores.append({"nombre": nombre, "hex": hexa.lower()})
        if not colores:
            raise ValueError("Define al menos un color con formato Nombre:#RRGGBB")
        return colores

    @staticmethod
    def parsear_tallas(texto):
        tallas = [t.strip().upper() for t in (texto or "").split(",") if t.strip()]
        if not tallas or any(t not in TALLAS_VALIDAS for t in tallas):
            raise ValueError("Tallas validas: " + ", ".join(TALLAS_VALIDAS))
        return tallas


class ProductoRepositorio:
    def __init__(self, bd):
        self.bd = bd

    def listar(self, solo_activos=True):
        sql = "SELECT * FROM productos" + (" WHERE activo = 1" if solo_activos else "") + " ORDER BY id"
        return [Producto.desde_fila(f) for f in self.bd.consultar(sql)]

    def por_id(self, pid):
        return Producto.desde_fila(self.bd.consultar_uno("SELECT * FROM productos WHERE id = ?", (pid,)))

    def crear(self, nombre, descripcion, precio, tallas, colores, imagen="", activo=1):
        return self.bd.ejecutar(
            "INSERT INTO productos (nombre, descripcion, precio, tallas, colores, imagen, activo) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (nombre, descripcion, precio, json.dumps(tallas), json.dumps(colores), imagen, activo))

    def actualizar(self, pid, nombre, descripcion, precio, tallas, colores, imagen, activo):
        self.bd.ejecutar(
            "UPDATE productos SET nombre=?, descripcion=?, precio=?, tallas=?, colores=?, imagen=?, activo=? "
            "WHERE id=?",
            (nombre, descripcion, precio, json.dumps(tallas), json.dumps(colores), imagen, activo, pid))

    def eliminar(self, pid):
        self.bd.ejecutar("DELETE FROM carrito_items WHERE producto_id = ?", (pid,))
        self.bd.ejecutar("DELETE FROM productos WHERE id = ?", (pid,))

    def sembrar_si_vacio(self):
        """Catalogo inicial (RF05/RF06)."""
        if self.listar(solo_activos=False):
            return
        tallas = ["S", "M", "L", "XL"]
        self.crear("Hoodie Clasico", "Algodon peinado de 280 g, capucha doble y bolsillo canguro. Ideal para estampados de uso diario.",
                   129000, tallas, COLORES_DEFAULT)
        self.crear("Hoodie Oversize", "Corte holgado, hombro caido y felpa french terry de 320 g. Mucho lienzo para disenos grandes.",
                   149000, tallas, COLORES_DEFAULT)
        self.crear("Hoodie Premium", "Algodon organico de 380 g, costuras reforzadas y punos acanalados. La prenda mas durable del taller.",
                   169000, tallas, COLORES_DEFAULT)

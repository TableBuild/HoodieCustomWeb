"""Modelo Usuario y su repositorio."""
from dataclasses import dataclass


@dataclass
class Usuario:
    id: int
    nombre: str
    correo: str
    password_hash: str
    telefono: str = ""
    direccion: str = ""
    rol: str = "Cliente"

    @property
    def es_admin(self):
        return self.rol == "Administrador"

    @classmethod
    def desde_fila(cls, f):
        if not f:
            return None
        return cls(f["id"], f["nombre"], f["correo"], f["password_hash"],
                   f["telefono"] or "", f["direccion"] or "", f["rol"])


class UsuarioRepositorio:
    def __init__(self, bd):
        self.bd = bd

    def crear(self, nombre, correo, password_hash, telefono, direccion, rol="Cliente"):
        return self.bd.ejecutar(
            "INSERT INTO usuarios (nombre, correo, password_hash, telefono, direccion, rol) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (nombre, correo, password_hash, telefono, direccion, rol))

    def por_correo(self, correo):
        return Usuario.desde_fila(self.bd.consultar_uno(
            "SELECT * FROM usuarios WHERE correo = ?", (correo,)))

    def por_id(self, uid):
        return Usuario.desde_fila(self.bd.consultar_uno(
            "SELECT * FROM usuarios WHERE id = ?", (uid,)))

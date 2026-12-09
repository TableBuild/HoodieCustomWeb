"""Registro, autenticacion y roles (RF01-RF04)."""
import re
import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

from .errores import ErrorNegocio

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_TEL = re.compile(r"^\+?\d{7,15}$")


class AuthService:
    def __init__(self, usuarios, auditoria):
        self.usuarios = usuarios
        self.auditoria = auditoria

    def registrar(self, nombre, correo, password, telefono, direccion, ip=None):
        nombre, correo = (nombre or "").strip(), (correo or "").strip().lower()
        telefono = re.sub(r"[\s\-()]", "", telefono or "")
        direccion = (direccion or "").strip()
        if len(nombre) < 2:
            raise ErrorNegocio("Escribe tu nombre completo.")
        if not _EMAIL.match(correo):
            raise ErrorNegocio("El correo no tiene un formato valido.")
        if len(password or "") < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
            raise ErrorNegocio("La contrasena debe tener al menos 8 caracteres, letras y numeros.")
        if not _TEL.match(telefono):
            raise ErrorNegocio("El telefono debe tener entre 7 y 15 digitos.")
        if len(direccion) < 5:
            raise ErrorNegocio("Escribe tu direccion.")
        if self.usuarios.por_correo(correo):
            raise ErrorNegocio("Ya existe una cuenta con ese correo.")
        try:
            uid = self.usuarios.crear(nombre, correo, generate_password_hash(password), telefono, direccion)
        except sqlite3.IntegrityError:
            raise ErrorNegocio("Ya existe una cuenta con ese correo.")
        self.auditoria.registrar("REGISTRO", correo, uid, ip)
        return self.usuarios.por_id(uid)

    def autenticar(self, correo, password, ip=None):
        correo = (correo or "").strip().lower()
        usuario = self.usuarios.por_correo(correo)
        if not usuario or not check_password_hash(usuario.password_hash, password or ""):
            self.auditoria.registrar("LOGIN_FALLIDO", correo, None, ip)
            raise ErrorNegocio("Correo o contrasena incorrectos.")
        self.auditoria.registrar("LOGIN", correo, usuario.id, ip)
        return usuario

    def asegurar_admin(self, correo, password):
        """Crea el administrador por defecto si no existe (RF04)."""
        if self.usuarios.por_correo(correo):
            return
        self.usuarios.crear("Administrador", correo, generate_password_hash(password),
                            "3000000000", "Bogota, Colombia", "Administrador")

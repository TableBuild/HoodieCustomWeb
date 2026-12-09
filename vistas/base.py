"""Clase base de controladores."""
import uuid

from flask import Blueprint, request, session


class Controlador:
    nombre = ""

    def __init__(self, ctx):
        self.ctx = ctx
        self.bp = Blueprint(self.nombre, __name__)
        self.rutas()

    def rutas(self):
        raise NotImplementedError

    def ruta(self, url, vista, metodos=("GET",)):
        self.bp.add_url_rule(url, vista.__name__, vista, methods=list(metodos))

    def registrar(self, app):
        app.register_blueprint(self.bp)

    @property
    def ip(self):
        return request.remote_addr

    @property
    def token_carrito(self):
        if "cart_token" not in session:
            session["cart_token"] = uuid.uuid4().hex
        return session["cart_token"]

    def usuario_actual(self):
        uid = session.get("usuario_id")
        return self.ctx.usuarios.por_id(uid) if uid else None

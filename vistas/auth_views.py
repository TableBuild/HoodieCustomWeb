"""Registro, login y logout (RF01-RF03)."""
from flask import flash, redirect, render_template, request, session, url_for

from servicios.errores import ErrorNegocio
from .base import Controlador


class AuthController(Controlador):
    nombre = "auth"

    def rutas(self):
        self.ruta("/registro", self.registro, ("GET", "POST"))
        self.ruta("/login", self.login, ("GET", "POST"))
        self.ruta("/logout", self.logout, ("POST",))

    @staticmethod
    def _destino_seguro(destino):
        return destino if destino and destino.startswith("/") and not destino.startswith("//") else ""

    def _iniciar_sesion(self, u):
        carrito = session.get("cart_token")
        session.clear()                       # evita fijacion de sesion
        if carrito:
            session["cart_token"] = carrito
        session.update(usuario_id=u.id, nombre=u.nombre, rol=u.rol)
        session.permanent = True

    def registro(self):
        if request.method == "POST":
            f = request.form
            try:
                u = self.ctx.auth.registrar(f.get("nombre"), f.get("correo"), f.get("password"),
                                            f.get("telefono"), f.get("direccion"), self.ip)
            except ErrorNegocio as e:
                flash(str(e), "error")
                return render_template("registro.html", datos=f), 400
            self._iniciar_sesion(u)
            flash("Tu cuenta esta lista. Ya puedes disenar tu hoodie.", "ok")
            return redirect(url_for("tienda.catalogo"))
        return render_template("registro.html", datos={})

    def login(self):
        siguiente = self._destino_seguro(request.values.get("next", ""))
        if request.method == "POST":
            try:
                u = self.ctx.auth.autenticar(request.form.get("correo"), request.form.get("password"), self.ip)
            except ErrorNegocio as e:
                flash(str(e), "error")
                return render_template("login.html", siguiente=siguiente), 401
            self._iniciar_sesion(u)
            return redirect(siguiente or url_for("admin.panel" if u.es_admin else "tienda.catalogo"))
        return render_template("login.html", siguiente=siguiente)

    def logout(self):
        self.ctx.auditoria.registrar("LOGOUT", session.get("nombre", ""), session.get("usuario_id"), self.ip)
        session.clear()
        flash("Sesion cerrada.", "ok")
        return redirect(url_for("tienda.index"))

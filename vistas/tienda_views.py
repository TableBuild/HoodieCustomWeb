"""Catalogo, personalizador, carrito, checkout y pedidos del cliente."""
from flask import Response, abort, flash, redirect, render_template, request, session, url_for

from servicios.errores import ErrorNegocio
from .base import Controlador
from .decoradores import login_required


class TiendaController(Controlador):
    nombre = "tienda"

    def rutas(self):
        self.ruta("/", self.index)
        self.ruta("/catalogo", self.catalogo)
        self.ruta("/personalizador", self.personalizador)
        self.ruta("/hoodie.svg", self.hoodie_svg)
        self.ruta("/carrito", self.carrito)
        self.ruta("/carrito/actualizar", self.carrito_actualizar, ("POST",))
        self.ruta("/carrito/eliminar", self.carrito_eliminar, ("POST",))
        self.ruta("/checkout", self.checkout)
        self.ruta("/checkout/crear", self.checkout_crear, ("POST",))
        self.ruta("/checkout/pagar/<referencia>", self.checkout_pagar)
        self.ruta("/pago/resultado", self.pago_resultado)
        self.ruta("/mis-pedidos", self.mis_pedidos)

    def index(self):
        return render_template("index.html", productos=self.ctx.productos.listar()[:3])

    def catalogo(self):
        return render_template("catalogo.html", productos=self.ctx.productos.listar())

    def personalizador(self):
        producto = self.ctx.productos.por_id(request.args.get("producto", type=int) or 0)
        if not producto or not producto.activo:
            flash("Elige primero un modelo base.", "error")
            return redirect(url_for("tienda.catalogo"))
        cfg = {"producto_id": producto.id, "nombre": producto.nombre, "precio": producto.precio,
               "tallas": producto.tallas, "colores": producto.colores}
        return render_template("personalizador.html", producto=producto, cfg=cfg)

    def hoodie_svg(self):
        svg = self.ctx.silueta.svg(request.args.get("color", ""), request.args.get("lado", "frente"))
        return Response(svg, mimetype="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})

    # ---- Carrito ----
    def carrito(self):
        return render_template("carrito.html", carrito=self.ctx.carrito.detalle(self.token_carrito))

    def carrito_actualizar(self):
        try:
            self.ctx.carrito.actualizar_cantidad(self.token_carrito, request.form.get("item_id", type=int),
                                                 request.form.get("cantidad"))
        except ErrorNegocio as e:
            flash(str(e), "error")
        return redirect(url_for("tienda.carrito"))

    def carrito_eliminar(self):
        self.ctx.carrito.eliminar(self.token_carrito, request.form.get("item_id", type=int))
        flash("Producto eliminado del carrito.", "ok")
        return redirect(url_for("tienda.carrito"))

    # ---- Checkout ----
    @login_required
    def checkout(self):
        carrito = self.ctx.carrito.detalle(self.token_carrito)
        if not carrito["items"]:
            flash("Tu carrito esta vacio.", "error")
            return redirect(url_for("tienda.catalogo"))
        return render_template("checkout.html", carrito=carrito, usuario=self.usuario_actual(),
                               localidades=self.ctx.logistica.listar(), orden=None)

    @login_required
    def checkout_crear(self):
        usuario = self.usuario_actual()
        try:
            orden = self.ctx.ordenes_srv.crear_desde_carrito(
                usuario, self.token_carrito, request.form.get("localidad"), request.form.get("direccion"),
                request.form.get("telefono"), self.ip)
        except ErrorNegocio as e:
            flash(str(e), "error")
            return redirect(url_for("tienda.checkout"))
        return redirect(url_for("tienda.checkout_pagar", referencia=orden.referencia))

    @login_required
    def checkout_pagar(self, referencia):
        orden = self.ctx.ordenes.por_referencia(referencia)
        if not orden or (orden.usuario_id != session["usuario_id"] and session.get("rol") != "Administrador"):
            abort(404)
        if orden.estado_pago == "pagada":
            return redirect(url_for("tienda.mis_pedidos"))
        return render_template("checkout.html", orden=orden, wompi=self.ctx.pagos.datos_widget(orden),
                               usuario=self.usuario_actual(), carrito=None, localidades=[])

    @login_required
    def pago_resultado(self):
        """Wompi redirige aqui con ?id=<transaccion>; el estado se valida contra la API de Wompi."""
        try:
            r = self.ctx.pagos.verificar_y_actualizar(request.args.get("id", ""), self.ip)
        except ErrorNegocio as e:
            flash(str(e), "error")
            return redirect(url_for("tienda.mis_pedidos"))
        if r["estado"] == "pagada":
            self.ctx.carrito.vaciar(self.token_carrito)
            flash(f"Pago aprobado. Tu pedido {r['referencia']} entra a confeccion.", "ok")
        elif r["estado"] == "rechazada":
            flash(f"El pago del pedido {r['referencia']} fue rechazado. Puedes intentarlo de nuevo.", "error")
        else:
            flash(f"El pago del pedido {r['referencia']} sigue pendiente de confirmacion.", "ok")
        return redirect(url_for("tienda.mis_pedidos"))

    @login_required
    def mis_pedidos(self):
        return render_template("mis_pedidos.html", ordenes=self.ctx.ordenes.listar_por_usuario(session["usuario_id"]))

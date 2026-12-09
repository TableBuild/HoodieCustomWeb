"""Panel de administracion: productos (CRUD), ordenes y reportes (RF07-RF09, RF29, RF31)."""
from flask import flash, jsonify, redirect, render_template, request, session, url_for

from modelos.orden import ESTADOS_PRODUCCION
from modelos.producto import Producto
from servicios.errores import ErrorNegocio
from .base import Controlador
from .decoradores import admin_required


class AdminController(Controlador):
    nombre = "admin"

    def rutas(self):
        self.ruta("/admin", self.panel)
        self.ruta("/admin/reportes", self.reportes)
        self.ruta("/admin/productos", self.producto_crear, ("POST",))
        self.ruta("/admin/productos/<int:pid>/editar", self.producto_editar, ("POST",))
        self.ruta("/admin/productos/<int:pid>/eliminar", self.producto_eliminar, ("POST",))
        self.ruta("/admin/ordenes/<int:oid>/estado", self.orden_estado, ("POST",))

    @admin_required
    def panel(self):
        return render_template("admin.html", productos=self.ctx.productos.listar(solo_activos=False),
                               ordenes=self.ctx.ordenes.listar_todas(), metricas=self.ctx.reportes.resumen(),
                               logs=self.ctx.auditoria.recientes(60), estados=ESTADOS_PRODUCCION)

    @admin_required
    def reportes(self):
        return jsonify(self.ctx.reportes.resumen())

    @staticmethod
    def _leer_producto(f):
        try:
            nombre = f.get("nombre", "").strip()
            if not nombre:
                raise ValueError("El nombre es obligatorio.")
            try:
                precio = int(f.get("precio", ""))
            except ValueError:
                raise ValueError("El precio debe ser un numero entero en COP.")
            if precio <= 0:
                raise ValueError("El precio debe ser mayor a cero.")
            return (nombre, f.get("descripcion", "").strip(), precio, Producto.parsear_tallas(f.get("tallas")),
                    Producto.parsear_colores(f.get("colores")), f.get("imagen", "").strip(),
                    1 if f.get("activo") else 0)
        except ValueError as e:
            raise ErrorNegocio(str(e))

    def _auditar(self, accion, detalle):
        self.ctx.auditoria.registrar(accion, detalle, session.get("usuario_id"), self.ip)

    @admin_required
    def producto_crear(self):
        try:
            datos = self._leer_producto(request.form)
            pid = self.ctx.productos.crear(*datos)
            self._auditar("PRODUCTO_CREADO", f"id={pid} {datos[0]}")
            flash("Producto creado.", "ok")
        except ErrorNegocio as e:
            flash(str(e), "error")
        return redirect(url_for("admin.panel") + "#productos")

    @admin_required
    def producto_editar(self, pid):
        try:
            if not self.ctx.productos.por_id(pid):
                raise ErrorNegocio("El producto no existe.")
            datos = self._leer_producto(request.form)
            self.ctx.productos.actualizar(pid, *datos)
            self._auditar("PRODUCTO_EDITADO", f"id={pid} {datos[0]} precio={datos[2]}")
            flash("Producto actualizado.", "ok")
        except ErrorNegocio as e:
            flash(str(e), "error")
        return redirect(url_for("admin.panel") + "#productos")

    @admin_required
    def producto_eliminar(self, pid):
        p = self.ctx.productos.por_id(pid)
        if p:
            self.ctx.productos.eliminar(pid)
            self._auditar("PRODUCTO_ELIMINADO", f"id={pid} {p.nombre}")
            flash("Producto eliminado.", "ok")
        return redirect(url_for("admin.panel") + "#productos")

    @admin_required
    def orden_estado(self, oid):
        try:
            self.ctx.ordenes_srv.cambiar_estado_produccion(oid, request.form.get("estado"),
                                                           session.get("usuario_id"), self.ip)
            flash("Estado de produccion actualizado.", "ok")
        except ErrorNegocio as e:
            flash(str(e), "error")
        return redirect(url_for("admin.panel") + "#ordenes")

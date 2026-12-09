"""API REST: carrito, localidades y verificacion de pagos."""
from flask import jsonify, request

from servicios.errores import ErrorNegocio
from .base import Controlador


class ApiController(Controlador):
    nombre = "api"

    def rutas(self):
        self.ruta("/api/carrito/agregar", self.carrito_agregar, ("POST",))
        self.ruta("/api/localidades", self.localidades)
        self.ruta("/api/pago/verificar", self.pago_verificar, ("GET", "POST"))

    def carrito_agregar(self):
        d = request.get_json(silent=True) or {}
        try:
            self.ctx.carrito.agregar(self.token_carrito, d.get("producto_id"), d.get("talla"), d.get("color"),
                                     d.get("cantidad", 1), d.get("vista_frente"), d.get("vista_espalda"), d.get("diseno"))
        except ErrorNegocio as e:
            return jsonify({"error": str(e)}), 400
        return jsonify({"ok": True, "unidades": self.ctx.carrito.cantidad_total(self.token_carrito)})

    def localidades(self):
        return jsonify(self.ctx.logistica.listar())

    def pago_verificar(self):
        """GET ?id=<tx> (retorno del usuario) o POST (webhook firmado de Wompi).
        En ambos casos el estado se consulta a la API de Wompi desde el servidor."""
        if request.method == "POST":
            evento = request.get_json(silent=True) or {}
            if not self.ctx.pagos.verificar_checksum_evento(evento):
                return jsonify({"error": "Firma del evento invalida."}), 401
            tx_id = ((evento.get("data") or {}).get("transaction") or {}).get("id")
        else:
            tx_id = request.args.get("id")
        try:
            return jsonify(self.ctx.pagos.verificar_y_actualizar(tx_id, self.ip))
        except ErrorNegocio as e:
            return jsonify({"error": str(e)}), 400

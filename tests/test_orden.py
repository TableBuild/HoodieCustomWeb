import hashlib
import unittest

from entorno import EntornoBase
from modelos.orden import Orden
from servicios.errores import ErrorNegocio


class PruebasLogisticaYOrden(EntornoBase):
    def test_fletes_por_localidad(self):
        lg = self.ctx.logistica
        self.assertEqual((lg.costo("Kennedy"), lg.costo("Chapinero"), lg.costo("Suba"), lg.costo("Usaquén")),
                         (10000, 8000, 12000, 10000))
        self.assertEqual(len(lg.FLETES), 20)
        with self.assertRaises(ErrorNegocio):
            lg.costo("Medellin")

    def test_orden_suma_flete_y_persiste_items(self):
        u = self.usuario()
        self.agregar_al_carrito(cantidad=2)
        o = self.ctx.ordenes_srv.crear_desde_carrito(u, "tok", "Suba", "Carrera 7 # 80-10", "3001234567")
        guardada = self.ctx.ordenes.por_referencia(o.referencia)
        self.assertEqual(guardada.total, 129000 * 2 + 12000)
        self.assertEqual((guardada.estado_pago, guardada.estado_produccion), ("pendiente", "Pendiente"))
        self.assertEqual(len(guardada.items), 1)
        self.assertEqual(guardada.items[0].cantidad, 2)
        self.assertEqual(Orden.calcular_total(100, 5), 105)

    def test_orden_con_carrito_vacio_falla(self):
        with self.assertRaises(ErrorNegocio):
            self.ctx.ordenes_srv.crear_desde_carrito(self.usuario(), "vacio", "Suba", "Calle 1 # 2-3", "3001234567")

    def test_cambio_estado_produccion_audita(self):
        u = self.usuario()
        self.agregar_al_carrito()
        o = self.ctx.ordenes_srv.crear_desde_carrito(u, "tok", "Kennedy", "Calle 1 # 2-3", "3001234567")
        self.ctx.ordenes_srv.cambiar_estado_produccion(o.id, "En Confección", u.id)
        self.assertEqual(self.ctx.ordenes.por_id(o.id).estado_produccion, "En Confección")
        with self.assertRaises(ErrorNegocio):
            self.ctx.ordenes_srv.cambiar_estado_produccion(o.id, "Inventado")
        self.assertIn("ESTADO_ORDEN", [l["accion"] for l in self.ctx.auditoria.recientes()])


class PruebasPagos(EntornoBase):
    def _orden(self):
        u = self.usuario()
        self.agregar_al_carrito()
        return self.ctx.ordenes_srv.crear_desde_carrito(u, "tok", "Chapinero", "Calle 1 # 2-3", "3001234567")

    def test_firma_de_integridad_sha256(self):
        esperado = hashlib.sha256(b"REF-1" + b"13700000" + b"COP" + b"integridad").hexdigest()
        self.assertEqual(self.ctx.pagos.generar_firma("REF-1", 13700000), esperado)

    def test_pago_aprobado_marca_orden_pagada(self):
        o = self._orden()
        self.http_data = {"reference": o.referencia, "amount_in_cents": o.total_centavos, "currency": "COP", "status": "APPROVED"}
        r = self.ctx.pagos.verificar_y_actualizar("tx-123")
        self.assertEqual(r["estado"], "pagada")
        self.assertEqual(self.ctx.ordenes.por_referencia(o.referencia).wompi_transaction_id, "tx-123")

    def test_pago_rechazado_y_monto_alterado(self):
        o = self._orden()
        self.http_data = {"reference": o.referencia, "amount_in_cents": o.total_centavos, "currency": "COP", "status": "DECLINED"}
        self.assertEqual(self.ctx.pagos.verificar_y_actualizar("tx-1")["estado"], "rechazada")
        self.http_data = {"reference": o.referencia, "amount_in_cents": 100, "currency": "COP", "status": "APPROVED"}
        with self.assertRaises(ErrorNegocio):
            self.ctx.pagos.verificar_y_actualizar("tx-2")

    def test_pago_aprobado_no_se_degrada(self):
        o = self._orden()
        base = {"reference": o.referencia, "amount_in_cents": o.total_centavos, "currency": "COP"}
        self.http_data = {**base, "status": "APPROVED"}
        self.ctx.pagos.verificar_y_actualizar("tx-ok")
        self.http_data = {**base, "status": "DECLINED"}
        self.ctx.pagos.verificar_y_actualizar("tx-late")
        self.assertEqual(self.ctx.ordenes.por_referencia(o.referencia).estado_pago, "pagada")

    def test_checksum_del_webhook(self):
        evento = {"data": {"transaction": {"id": "tx-9", "status": "APPROVED", "amount_in_cents": 5000}},
                  "signature": {"properties": ["transaction.id", "transaction.status", "transaction.amount_in_cents"]},
                  "timestamp": 1700000000}
        cadena = "tx-9" "APPROVED" "5000" "1700000000" "eventos"
        evento["signature"]["checksum"] = hashlib.sha256(cadena.encode()).hexdigest()
        self.assertTrue(self.ctx.pagos.verificar_checksum_evento(evento))
        evento["signature"]["checksum"] = "0" * 64
        self.assertFalse(self.ctx.pagos.verificar_checksum_evento(evento))

    def test_rutas_admin_protegidas_y_flujo_http(self):
        from app import crear_app
        app = crear_app(self.ctx.config)
        c = app.test_client()
        self.assertEqual(c.get("/admin").status_code, 302)           # sin sesion -> login
        self.assertEqual(c.get("/catalogo").status_code, 200)
        self.assertEqual(c.post("/login", data={"correo": "x", "password": "y"}).status_code, 400)  # sin CSRF


if __name__ == "__main__":
    unittest.main()

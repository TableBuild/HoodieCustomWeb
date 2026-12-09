import unittest

from entorno import PNG, EntornoBase
from servicios.errores import ErrorNegocio


class PruebasCarrito(EntornoBase):
    def test_totales_usan_precio_del_servidor(self):
        self.agregar_al_carrito(cantidad=2)                  # Clasico 129.000 x 2
        self.agregar_al_carrito(cantidad=1, producto_id=3)   # Premium 169.000
        d = self.ctx.carrito.detalle("tok")
        self.assertEqual(d["subtotal"], 129000 * 2 + 169000)
        self.assertEqual(d["unidades"], 3)

    def test_actualizar_cantidad_recalcula(self):
        self.agregar_al_carrito()
        item = self.ctx.carrito.detalle("tok")["items"][0]
        self.ctx.carrito.actualizar_cantidad("tok", item["id"], 5)
        self.assertEqual(self.ctx.carrito.detalle("tok")["subtotal"], 129000 * 5)

    def test_eliminar_item_y_aislamiento_por_token(self):
        self.agregar_al_carrito()
        item = self.ctx.carrito.detalle("tok")["items"][0]
        self.ctx.carrito.eliminar("otro-token", item["id"])      # no debe borrar
        self.assertEqual(len(self.ctx.carrito.detalle("tok")["items"]), 1)
        self.ctx.carrito.eliminar("tok", item["id"])
        self.assertEqual(self.ctx.carrito.detalle("tok")["items"], [])

    def test_valida_talla_color_cantidad_e_imagen(self):
        diseno = {"frente": {}, "espalda": {}}
        for args in [("XXL", "Negro", 1, PNG), ("M", "Fucsia", 1, PNG), ("M", "Negro", 0, PNG), ("M", "Negro", 1, "http://x")]:
            with self.assertRaises(ErrorNegocio):
                self.ctx.carrito.agregar("tok", 1, args[0], args[1], args[2], args[3], PNG, diseno)


if __name__ == "__main__":
    unittest.main()

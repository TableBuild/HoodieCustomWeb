"""Repositorio del carrito (persistido en BD por token de sesion)."""


class CarritoRepositorio:
    def __init__(self, bd):
        self.bd = bd

    def agregar(self, token, producto_id, talla, color, cantidad, vista_frente, vista_espalda, diseno_json):
        return self.bd.ejecutar(
            "INSERT INTO carrito_items (token, producto_id, talla, color, cantidad, vista_frente, vista_espalda, diseno_json) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (token, producto_id, talla, color, cantidad, vista_frente, vista_espalda, diseno_json))

    def listar(self, token):
        return self.bd.consultar("SELECT * FROM carrito_items WHERE token = ? ORDER BY id", (token,))

    def actualizar_cantidad(self, item_id, token, cantidad):
        self.bd.ejecutar("UPDATE carrito_items SET cantidad = ? WHERE id = ? AND token = ?",
                         (cantidad, item_id, token))

    def eliminar(self, item_id, token):
        self.bd.ejecutar("DELETE FROM carrito_items WHERE id = ? AND token = ?", (item_id, token))

    def vaciar(self, token):
        self.bd.ejecutar("DELETE FROM carrito_items WHERE token = ?", (token,))

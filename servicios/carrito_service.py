"""Logica del carrito de compras (RF16-RF19)."""
import json

from .errores import ErrorNegocio

PREFIJO_PNG = "data:image/png;base64,"
MAX_VISTA = 3_000_000      # caracteres por miniatura
MAX_DISENO = 8_000_000     # caracteres por JSON de diseno
MAX_CANTIDAD = 50


class CarritoService:
    def __init__(self, carrito_repo, producto_repo):
        self.repo = carrito_repo
        self.productos = producto_repo

    @staticmethod
    def _vista_valida(v):
        if not isinstance(v, str) or not v.startswith(PREFIJO_PNG) or len(v) > MAX_VISTA:
            raise ErrorNegocio("La vista previa del diseno no es valida. Intenta de nuevo.")
        return v

    def agregar(self, token, producto_id, talla, color, cantidad, vista_frente, vista_espalda, diseno):
        producto = self.productos.por_id(producto_id)
        if not producto or not producto.activo:
            raise ErrorNegocio("El producto no existe.")
        if talla not in producto.tallas:
            raise ErrorNegocio("Talla no disponible para este producto.")
        if color not in producto.nombres_colores():
            raise ErrorNegocio("Color no disponible para este producto.")
        cantidad = self._cantidad(cantidad)
        if not isinstance(diseno, dict):
            raise ErrorNegocio("El diseno no es valido.")
        diseno_json = json.dumps(diseno)
        if len(diseno_json) > MAX_DISENO:
            raise ErrorNegocio("El diseno es demasiado pesado. Usa imagenes mas pequenas.")
        return self.repo.agregar(token, producto.id, talla, color, cantidad,
                                 self._vista_valida(vista_frente), self._vista_valida(vista_espalda), diseno_json)

    @staticmethod
    def _cantidad(valor):
        try:
            cantidad = int(valor)
        except (TypeError, ValueError):
            raise ErrorNegocio("Cantidad invalida.")
        if not 1 <= cantidad <= MAX_CANTIDAD:
            raise ErrorNegocio(f"La cantidad debe estar entre 1 y {MAX_CANTIDAD}.")
        return cantidad

    def actualizar_cantidad(self, token, item_id, cantidad):
        self.repo.actualizar_cantidad(item_id, token, self._cantidad(cantidad))

    def eliminar(self, token, item_id):
        self.repo.eliminar(item_id, token)

    def vaciar(self, token):
        self.repo.vaciar(token)

    @staticmethod
    def calcular_totales(items):
        return sum(i["subtotal"] for i in items)

    def detalle(self, token):
        """Items con precio vigente (siempre desde la BD, nunca desde el cliente) y totales."""
        items = []
        for f in self.repo.listar(token):
            p = self.productos.por_id(f["producto_id"])
            if not p:
                continue
            items.append({**f, "nombre": p.nombre, "precio_unitario": p.precio,
                          "subtotal": p.precio * f["cantidad"]})
        return {"items": items, "subtotal": self.calcular_totales(items),
                "unidades": sum(i["cantidad"] for i in items)}

    def cantidad_total(self, token):
        return sum(f["cantidad"] for f in self.repo.listar(token))

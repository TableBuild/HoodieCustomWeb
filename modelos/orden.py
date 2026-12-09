"""Modelos Orden / ItemOrden y repositorio relacional."""
import json
from dataclasses import dataclass, field

ESTADOS_PRODUCCION = ("Pendiente", "En Confección", "Enviado", "Entregado")
ESTADOS_PAGO = ("pendiente", "pagada", "rechazada")
_TIPOS_TEXTO = ("i-text", "text", "textbox")


@dataclass
class ItemOrden:
    nombre_producto: str
    talla: str
    color: str
    cantidad: int
    precio_unitario: int
    vista_frente: str = ""
    vista_espalda: str = ""
    diseno_json: str = "{}"
    producto_id: int = None
    id: int = None
    orden_id: int = None

    @property
    def subtotal(self):
        return self.precio_unitario * self.cantidad

    def especificaciones(self):
        """Ficha tecnica para confeccion: textos, fuentes, colores e imagenes por lado."""
        try:
            diseno = json.loads(self.diseno_json or "{}")
        except ValueError:
            diseno = {}
        ficha = {}
        for lado in ("frente", "espalda"):
            objs = (diseno.get(lado) or {}).get("objects", [])
            ficha[lado] = {
                "textos": [{
                    "texto": o.get("text", ""), "fuente": o.get("fontFamily", ""),
                    "color": o.get("fill", ""),
                    "estilo": " ".join(x for x in (
                        "negrita" if o.get("fontWeight") == "bold" else "",
                        "cursiva" if o.get("fontStyle") == "italic" else "",
                        "subrayado" if o.get("underline") else "") if x) or "normal",
                } for o in objs if o.get("type") in _TIPOS_TEXTO],
                "imagenes": sum(1 for o in objs if o.get("type") == "image"),
            }
        return ficha


@dataclass
class Orden:
    referencia: str
    usuario_id: int
    localidad: str
    direccion_envio: str
    subtotal: int
    flete: int
    nombre_cliente: str = ""
    correo_cliente: str = ""
    telefono: str = ""
    estado_pago: str = "pendiente"
    estado_produccion: str = "Pendiente"
    wompi_transaction_id: str = None
    creado: str = ""
    id: int = None
    items: list = field(default_factory=list)

    @staticmethod
    def calcular_total(subtotal, flete):
        return int(subtotal) + int(flete)

    @property
    def total(self):
        return self.calcular_total(self.subtotal, self.flete)

    @property
    def total_centavos(self):
        return self.total * 100

    @classmethod
    def desde_fila(cls, f):
        return cls(f["referencia"], f["usuario_id"], f["localidad"], f["direccion_envio"],
                   f["subtotal"], f["flete"], f["nombre_cliente"] or "", f["correo_cliente"] or "",
                   f["telefono"] or "", f["estado_pago"], f["estado_produccion"],
                   f["wompi_transaction_id"], f["creado"], f["id"])


class OrdenRepositorio:
    def __init__(self, bd):
        self.bd = bd

    def crear(self, orden):
        """Inserta la orden y sus items en una sola transaccion (RF23, RF27)."""
        with self.bd.conexion() as con:
            oid = con.execute(
                "INSERT INTO ordenes (referencia, usuario_id, nombre_cliente, correo_cliente, telefono, localidad, "
                "direccion_envio, subtotal, flete, total, estado_pago, estado_produccion) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (orden.referencia, orden.usuario_id, orden.nombre_cliente, orden.correo_cliente, orden.telefono,
                 orden.localidad, orden.direccion_envio, orden.subtotal, orden.flete, orden.total,
                 orden.estado_pago, orden.estado_produccion)).lastrowid
            for it in orden.items:
                con.execute(
                    "INSERT INTO items_orden (orden_id, producto_id, nombre_producto, talla, color, cantidad, "
                    "precio_unitario, vista_frente, vista_espalda, diseno_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (oid, it.producto_id, it.nombre_producto, it.talla, it.color, it.cantidad,
                     it.precio_unitario, it.vista_frente, it.vista_espalda, it.diseno_json))
        return oid

    def _hidratar(self, filas):
        ordenes = [Orden.desde_fila(f) for f in filas]
        for o in ordenes:
            o.items = [ItemOrden(f["nombre_producto"], f["talla"], f["color"], f["cantidad"], f["precio_unitario"],
                                 f["vista_frente"] or "", f["vista_espalda"] or "", f["diseno_json"] or "{}",
                                 f["producto_id"], f["id"], f["orden_id"])
                       for f in self.bd.consultar("SELECT * FROM items_orden WHERE orden_id = ? ORDER BY id", (o.id,))]
        return ordenes

    def por_id(self, oid):
        r = self._hidratar(self.bd.consultar("SELECT * FROM ordenes WHERE id = ?", (oid,)))
        return r[0] if r else None

    def por_referencia(self, ref):
        r = self._hidratar(self.bd.consultar("SELECT * FROM ordenes WHERE referencia = ?", (ref,)))
        return r[0] if r else None

    def listar_por_usuario(self, uid):
        return self._hidratar(self.bd.consultar("SELECT * FROM ordenes WHERE usuario_id = ? ORDER BY id DESC", (uid,)))

    def listar_todas(self):
        return self._hidratar(self.bd.consultar("SELECT * FROM ordenes ORDER BY id DESC"))

    def actualizar_pago(self, referencia, estado, transaction_id):
        self.bd.ejecutar("UPDATE ordenes SET estado_pago = ?, wompi_transaction_id = ? WHERE referencia = ?",
                         (estado, transaction_id, referencia))

    def actualizar_produccion(self, oid, estado):
        self.bd.ejecutar("UPDATE ordenes SET estado_produccion = ? WHERE id = ?", (estado, oid))

    def metricas(self):
        """Datos agregados para reportes (RF31)."""
        v = self.bd.consultar_uno("SELECT COALESCE(SUM(total),0) AS t, COUNT(*) AS n FROM ordenes WHERE estado_pago='pagada'")
        total = self.bd.consultar_uno("SELECT COUNT(*) AS n FROM ordenes")["n"]
        por_prod = {e: 0 for e in ESTADOS_PRODUCCION}
        for f in self.bd.consultar("SELECT estado_produccion AS e, COUNT(*) AS n FROM ordenes GROUP BY estado_produccion"):
            por_prod[f["e"]] = f["n"]
        por_pago = {e: 0 for e in ESTADOS_PAGO}
        for f in self.bd.consultar("SELECT estado_pago AS e, COUNT(*) AS n FROM ordenes GROUP BY estado_pago"):
            por_pago[f["e"]] = f["n"]
        locs = self.bd.consultar(
            "SELECT localidad, COUNT(*) AS pedidos, COALESCE(SUM(total),0) AS ventas FROM ordenes "
            "GROUP BY localidad ORDER BY pedidos DESC, ventas DESC LIMIT 5")
        return {"ventas_totales": v["t"], "pedidos_pagados": v["n"], "total_pedidos": total,
                "pedidos_por_estado": por_prod, "pedidos_por_estado_pago": por_pago, "localidades_top": locs}

"""Creacion de ordenes a partir del carrito (RF20-RF23, RF29)."""
import uuid
from datetime import datetime, timezone

from modelos.orden import ESTADOS_PRODUCCION, ItemOrden, Orden
from .errores import ErrorNegocio


class OrdenService:
    def __init__(self, ordenes, carrito_service, logistica, auditoria):
        self.ordenes = ordenes
        self.carrito = carrito_service
        self.logistica = logistica
        self.auditoria = auditoria

    @staticmethod
    def generar_referencia():
        return f"HC-{datetime.now(timezone.utc):%Y%m%d%H%M%S}-{uuid.uuid4().hex[:6].upper()}"

    def crear_desde_carrito(self, usuario, token, localidad, direccion, telefono, ip=None):
        direccion, telefono = (direccion or "").strip(), (telefono or "").strip()
        if len(direccion) < 5:
            raise ErrorNegocio("Escribe la direccion de entrega.")
        if len(telefono) < 7:
            raise ErrorNegocio("Escribe un telefono de contacto.")
        detalle = self.carrito.detalle(token)
        if not detalle["items"]:
            raise ErrorNegocio("Tu carrito esta vacio.")
        flete = self.logistica.costo(localidad)
        orden = Orden(self.generar_referencia(), usuario.id, localidad, direccion, detalle["subtotal"], flete,
                      usuario.nombre, usuario.correo, telefono)
        for i in detalle["items"]:
            orden.items.append(ItemOrden(i["nombre"], i["talla"], i["color"], i["cantidad"], i["precio_unitario"],
                                         i["vista_frente"], i["vista_espalda"], i["diseno_json"], i["producto_id"]))
        orden.id = self.ordenes.crear(orden)
        self.auditoria.registrar("ORDEN_CREADA", f"{orden.referencia} total={orden.total}", usuario.id, ip)
        return orden

    def cambiar_estado_produccion(self, orden_id, estado, usuario_id=None, ip=None):
        if estado not in ESTADOS_PRODUCCION:
            raise ErrorNegocio("Estado de produccion invalido.")
        orden = self.ordenes.por_id(orden_id)
        if not orden:
            raise ErrorNegocio("La orden no existe.")
        self.ordenes.actualizar_produccion(orden_id, estado)
        self.auditoria.registrar("ESTADO_ORDEN", f"{orden.referencia}: {orden.estado_produccion} -> {estado}", usuario_id, ip)

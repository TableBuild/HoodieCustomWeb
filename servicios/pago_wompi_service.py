"""Integracion con Wompi Sandbox (RF24-RF26)."""
import hashlib
import hmac
import re

import requests

from .errores import ErrorNegocio

_ID_TX = re.compile(r"^[\w\-]{3,64}$")


class PagoWompiService:
    ESTADOS = {"APPROVED": "pagada", "DECLINED": "rechazada", "ERROR": "rechazada",
               "VOIDED": "rechazada", "PENDING": "pendiente"}

    def __init__(self, ordenes, auditoria, public_key, integrity_secret, events_secret,
                 api_url="https://sandbox.wompi.co/v1", base_url="http://localhost:5000", http_get=None):
        self.ordenes, self.auditoria = ordenes, auditoria
        self.public_key, self.integrity_secret, self.events_secret = public_key, integrity_secret, events_secret
        self.api_url, self.base_url = api_url.rstrip("/"), base_url.rstrip("/")
        self._get = http_get or requests.get   # inyectable para pruebas

    def generar_firma(self, referencia, monto_centavos, moneda="COP"):
        """SHA-256 de referencia + monto en centavos + moneda + secreto de integridad."""
        cadena = f"{referencia}{int(monto_centavos)}{moneda}{self.integrity_secret}"
        return hashlib.sha256(cadena.encode("utf-8")).hexdigest()

    def datos_widget(self, orden):
        return {"public_key": self.public_key, "currency": "COP", "amount_in_cents": orden.total_centavos,
                "reference": orden.referencia,
                "signature": self.generar_firma(orden.referencia, orden.total_centavos),
                "redirect_url": f"{self.base_url}/pago/resultado"}

    @classmethod
    def mapear_estado(cls, estado_wompi):
        return cls.ESTADOS.get((estado_wompi or "").upper(), "pendiente")

    def consultar_transaccion(self, tx_id):
        if not _ID_TX.match(tx_id or ""):
            raise ErrorNegocio("Identificador de transaccion invalido.")
        try:
            resp = self._get(f"{self.api_url}/transactions/{tx_id}", timeout=10)
        except requests.RequestException:
            raise ErrorNegocio("No se pudo contactar a Wompi. Intenta de nuevo en unos minutos.")
        if resp.status_code != 200:
            raise ErrorNegocio("Wompi no encontro la transaccion.")
        return resp.json().get("data") or {}

    def verificar_y_actualizar(self, tx_id, ip=None):
        """Consulta el estado REAL en Wompi (servidor a servidor) y actualiza la orden."""
        datos = self.consultar_transaccion(tx_id)
        orden = self.ordenes.por_referencia(datos.get("reference"))
        if not orden:
            raise ErrorNegocio("La transaccion no corresponde a ninguna orden.")
        if int(datos.get("amount_in_cents") or 0) != orden.total_centavos or datos.get("currency") != "COP":
            self.auditoria.registrar("PAGO_MONTO_INVALIDO", f"{orden.referencia} tx={tx_id}", orden.usuario_id, ip)
            raise ErrorNegocio("El monto de la transaccion no coincide con la orden.")
        estado = self.mapear_estado(datos.get("status"))
        if orden.estado_pago != "pagada":      # un pago aprobado nunca se degrada
            self.ordenes.actualizar_pago(orden.referencia, estado, tx_id)
        else:
            estado = "pagada"
        self.auditoria.registrar("PAGO_" + estado.upper(), f"{orden.referencia} tx={tx_id} wompi={datos.get('status')}",
                                 orden.usuario_id, ip)
        return {"referencia": orden.referencia, "estado": estado, "wompi_status": datos.get("status")}

    def verificar_checksum_evento(self, evento):
        """Valida la firma de un evento webhook de Wompi."""
        if not self.events_secret:
            return False
        try:
            firma = evento["signature"]
            valores = []
            for prop in firma["properties"]:
                v = evento["data"]
                for k in prop.split("."):
                    v = v[k]
                valores.append(str(v))
            cadena = "".join(valores) + str(evento["timestamp"]) + self.events_secret
        except (KeyError, TypeError):
            return False
        esperado = hashlib.sha256(cadena.encode("utf-8")).hexdigest()
        return hmac.compare_digest(esperado, str(firma.get("checksum", "")).lower())

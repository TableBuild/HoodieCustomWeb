"""Utilidades compartidas por las pruebas: BD temporal y servicios reales."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import Configuracion, construir_contexto  # noqa: E402

PNG = "data:image/png;base64,iVBORw0KGgo="


class RespuestaFalsa:
    def __init__(self, data, status=200):
        self._data, self.status_code = data, status

    def json(self):
        return {"data": self._data}


class EntornoBase(unittest.TestCase):
    http_data = {}

    def setUp(self):
        fd, self.ruta = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        cfg = Configuracion(DATABASE_PATH=self.ruta, SECRET_KEY="test", WOMPI_PUBLIC_KEY="pub_test_x",
                            WOMPI_INTEGRITY_SECRET="integridad", WOMPI_EVENTS_SECRET="eventos")
        self.ctx = construir_contexto(cfg, http_get=lambda url, timeout=10: RespuestaFalsa(self.http_data))

    def tearDown(self):
        os.remove(self.ruta)

    def usuario(self, correo="ana@correo.co"):
        return self.ctx.auth.registrar("Ana Perez", correo, "Clave1234", "3001234567", "Calle 1 # 2-3")

    def agregar_al_carrito(self, token="tok", cantidad=1, producto_id=1):
        self.ctx.carrito.agregar(token, producto_id, "M", "Negro", cantidad, PNG, PNG, {"frente": {"objects": []}, "espalda": {"objects": []}})

"""Logistica local: fletes por localidad de Bogota (RF20-RF22)."""
from .errores import ErrorNegocio


class LogisticaService:
    FLETES = {
        "Usaquén": 10000, "Chapinero": 8000, "Santa Fe": 8000, "San Cristóbal": 11000,
        "Usme": 14000, "Tunjuelito": 11000, "Bosa": 13000, "Kennedy": 10000,
        "Fontibón": 9000, "Engativá": 10000, "Suba": 12000, "Barrios Unidos": 8000,
        "Teusaquillo": 8000, "Los Mártires": 8000, "Antonio Nariño": 9000,
        "Puente Aranda": 9000, "La Candelaria": 8000, "Rafael Uribe Uribe": 11000,
        "Ciudad Bolívar": 14000, "Sumapaz": 25000,
    }

    def listar(self):
        return [{"nombre": n, "flete": c} for n, c in self.FLETES.items()]

    def costo(self, localidad):
        if localidad not in self.FLETES:
            raise ErrorNegocio("Selecciona una localidad valida de Bogota.")
        return self.FLETES[localidad]

    def calcular_total(self, subtotal, localidad):
        return int(subtotal) + self.costo(localidad)

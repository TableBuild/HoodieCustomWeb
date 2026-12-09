"""Metricas administrativas (RF31)."""


class ReporteService:
    def __init__(self, ordenes):
        self.ordenes = ordenes

    def resumen(self):
        return self.ordenes.metricas()

"""Imprime el reporte de ventas en consola (RF31).  Uso: python scripts/generar_reporte.py [--json]"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import Configuracion  # noqa: E402
from modelos.base_datos import BaseDatos  # noqa: E402
from modelos.orden import OrdenRepositorio  # noqa: E402
from servicios.reporte_service import ReporteService  # noqa: E402

if __name__ == "__main__":
    r = ReporteService(OrdenRepositorio(BaseDatos(Configuracion().DATABASE_PATH))).resumen()
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"Ventas confirmadas: ${r['ventas_totales']:,} COP  ({r['pedidos_pagados']} pagados de {r['total_pedidos']})")
        print("Pedidos por estado de produccion:")
        for e, n in r["pedidos_por_estado"].items():
            print(f"  {e:<15}{n}")
        print("Localidades con mayor demanda:")
        for l in r["localidades_top"]:
            print(f"  {l['localidad']:<20}{l['pedidos']} pedidos  ${l['ventas']:,}")

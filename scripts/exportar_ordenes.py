"""Exporta las ordenes a JSON y CSV (ficha tecnica para el taller de estampado) - RF30.

Uso:  python scripts/exportar_ordenes.py [--salida exports] [--solo-pagadas]
Genera: ordenes.json, ficha_taller.csv y previews/<referencia>_<item>_<lado>.png
"""
import argparse
import base64
import csv
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import Configuracion  # noqa: E402
from modelos.base_datos import BaseDatos  # noqa: E402
from modelos.orden import OrdenRepositorio  # noqa: E402

COLUMNAS = ["referencia", "estado_pago", "estado_produccion", "cliente", "telefono", "localidad", "direccion",
            "item", "producto", "talla", "color", "cantidad", "textos_frente", "imagenes_frente",
            "textos_espalda", "imagenes_espalda", "preview_frente", "preview_espalda", "creado"]


def _guardar_png(data_uri, ruta):
    if data_uri and data_uri.startswith("data:image/png;base64,"):
        with open(ruta, "wb") as f:
            f.write(base64.b64decode(data_uri.split(",", 1)[1]))
        return ruta
    return ""


def _textos(lado):
    return " | ".join(f"{t['texto']} [{t['fuente']}, {t['color']}, {t['estilo']}]" for t in lado["textos"])


def exportar(repo, salida, solo_pagadas=False):
    os.makedirs(os.path.join(salida, "previews"), exist_ok=True)
    ordenes = [o for o in repo.listar_todas() if not solo_pagadas or o.estado_pago == "pagada"]
    registros, filas = [], []
    for o in ordenes:
        items = []
        for n, it in enumerate(o.items, 1):
            ficha = it.especificaciones()
            base = os.path.join(salida, "previews", f"{o.referencia}_{n}")
            pf, pe = _guardar_png(it.vista_frente, base + "_frente.png"), _guardar_png(it.vista_espalda, base + "_espalda.png")
            items.append({"producto": it.nombre_producto, "talla": it.talla, "color": it.color, "cantidad": it.cantidad,
                          "precio_unitario": it.precio_unitario, "ficha_tecnica": ficha, "preview_frente": pf,
                          "preview_espalda": pe})
            filas.append({"referencia": o.referencia, "estado_pago": o.estado_pago, "estado_produccion": o.estado_produccion,
                          "cliente": o.nombre_cliente, "telefono": o.telefono, "localidad": o.localidad,
                          "direccion": o.direccion_envio, "item": n, "producto": it.nombre_producto, "talla": it.talla,
                          "color": it.color, "cantidad": it.cantidad, "textos_frente": _textos(ficha["frente"]),
                          "imagenes_frente": ficha["frente"]["imagenes"], "textos_espalda": _textos(ficha["espalda"]),
                          "imagenes_espalda": ficha["espalda"]["imagenes"], "preview_frente": pf, "preview_espalda": pe,
                          "creado": o.creado})
        registros.append({"referencia": o.referencia, "estado_pago": o.estado_pago, "estado_produccion": o.estado_produccion,
                          "cliente": o.nombre_cliente, "telefono": o.telefono, "localidad": o.localidad,
                          "direccion": o.direccion_envio, "subtotal": o.subtotal, "flete": o.flete, "total": o.total,
                          "creado": o.creado, "items": items})
    with open(os.path.join(salida, "ordenes.json"), "w", encoding="utf-8") as f:
        json.dump(registros, f, ensure_ascii=False, indent=2)
    with open(os.path.join(salida, "ficha_taller.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS)
        w.writeheader()
        w.writerows(filas)
    return len(ordenes), len(filas)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--salida", default="exports")
    ap.add_argument("--solo-pagadas", action="store_true")
    a = ap.parse_args()
    inicio = time.perf_counter()
    n_ord, n_items = exportar(OrdenRepositorio(BaseDatos(Configuracion().DATABASE_PATH)), a.salida, a.solo_pagadas)
    print(f"{n_ord} ordenes / {n_items} items exportados a '{a.salida}' en {time.perf_counter() - inicio:.2f} s")

"""Genera por codigo la silueta SVG del hoodie (sin imagenes externas)."""
import re

_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
_CUERPO = ("M130 70 L70 95 Q40 110 28 160 L12 330 Q10 345 28 349 L66 357 Q80 359 84 345 L104 215 L104 445 "
           "Q104 455 114 455 L286 455 Q296 455 296 445 L296 215 L316 345 Q320 359 334 357 L372 349 "
           "Q390 345 388 330 L372 160 Q360 110 330 95 L270 70 Z")


class SiluetaService:
    @staticmethod
    def _tono(color):
        n = int(color[1:], 16)
        r, g, b = n >> 16, (n >> 8) & 255, n & 255
        return (r * 299 + g * 587 + b * 114) / 1000

    def svg(self, color="#1c1c1e", lado="frente"):
        color = color if _HEX.match(color or "") else "#1c1c1e"
        trazo = "rgba(255,255,255,.35)" if self._tono(color) < 110 else "rgba(0,0,0,.30)"
        sombra = "rgba(0,0,0,.18)"
        if lado == "espalda":
            detalle = (f'<path d="M130 70 Q130 150 200 175 Q270 150 270 70 Q200 40 130 70 Z" fill="{sombra}" stroke="{trazo}" stroke-width="2"/>'
                       f'<path d="M200 175 L200 440" stroke="{trazo}" stroke-width="2" stroke-dasharray="6 5" fill="none"/>')
        else:
            detalle = (f'<path d="M140 72 Q200 150 260 72 Q200 40 140 72 Z" fill="{sombra}" stroke="{trazo}" stroke-width="2"/>'
                       f'<path d="M180 112 L176 190 M220 112 L224 190" stroke="{trazo}" stroke-width="3" fill="none"/>'
                       f'<path d="M135 330 L265 330 L282 395 L118 395 Z" fill="none" stroke="{trazo}" stroke-width="2"/>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 480">'
                f'<path d="{_CUERPO}" fill="{color}" stroke="{trazo}" stroke-width="2" stroke-linejoin="round"/>'
                f'<path d="M104 420 L296 420 L296 445 Q296 455 286 455 L114 455 Q104 455 104 445 Z" fill="{sombra}"/>'
                f'<path d="M13 315 L88 331 M387 315 L312 331" stroke="{trazo}" stroke-width="2" fill="none"/>'
                f'{detalle}</svg>')

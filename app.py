"""HoodieCustom - punto de entrada, configuracion y composicion de dependencias."""
import os
import secrets
from datetime import timedelta
from types import SimpleNamespace

from dotenv import load_dotenv
from flask import Flask, abort, request, session

from modelos.auditoria import AuditoriaRepositorio
from modelos.base_datos import BaseDatos
from modelos.carrito import CarritoRepositorio
from modelos.orden import OrdenRepositorio
from modelos.producto import ProductoRepositorio
from modelos.usuario import UsuarioRepositorio
from servicios.auditoria_service import AuditoriaService
from servicios.auth_service import AuthService
from servicios.carrito_service import CarritoService
from servicios.logistica_service import LogisticaService
from servicios.orden_service import OrdenService
from servicios.pago_wompi_service import PagoWompiService
from servicios.reporte_service import ReporteService
from servicios.silueta_service import SiluetaService
from vistas.admin_views import AdminController
from vistas.api_views import ApiController
from vistas.auth_views import AuthController
from vistas.tienda_views import TiendaController

load_dotenv()


class Configuracion:
    """Lee la configuracion del entorno (.env). Los kwargs sobrescriben (usado en pruebas)."""

    def __init__(self, **kw):
        def v(clave, defecto=""):
            return kw.get(clave, os.environ.get(clave, defecto))
        self.SECRET_KEY = v("SECRET_KEY") or secrets.token_hex(32)
        self.DATABASE_PATH = v("DATABASE_PATH", "hoodies.db")
        self.APP_BASE_URL = v("APP_BASE_URL", "http://localhost:5000")
        self.SESSION_COOKIE_SECURE = str(v("SESSION_COOKIE_SECURE", "0")) == "1"
        self.ADMIN_EMAIL = v("ADMIN_EMAIL", "admin@hoodiecustom.co")
        self.ADMIN_PASSWORD = v("ADMIN_PASSWORD", "Admin#2025")
        self.WOMPI_PUBLIC_KEY = v("WOMPI_PUBLIC_KEY")
        self.WOMPI_INTEGRITY_SECRET = v("WOMPI_INTEGRITY_SECRET")
        self.WOMPI_EVENTS_SECRET = v("WOMPI_EVENTS_SECRET")
        self.WOMPI_API_URL = v("WOMPI_API_URL", "https://sandbox.wompi.co/v1")


def construir_contexto(config, http_get=None):
    """Contenedor de dependencias: repositorios -> servicios."""
    bd = BaseDatos(config.DATABASE_PATH)
    bd.inicializar()
    c = SimpleNamespace(config=config, bd=bd)
    c.usuarios, c.productos = UsuarioRepositorio(bd), ProductoRepositorio(bd)
    c.carritos, c.ordenes = CarritoRepositorio(bd), OrdenRepositorio(bd)
    c.auditoria = AuditoriaService(AuditoriaRepositorio(bd))
    c.auth = AuthService(c.usuarios, c.auditoria)
    c.carrito = CarritoService(c.carritos, c.productos)
    c.logistica = LogisticaService()
    c.ordenes_srv = OrdenService(c.ordenes, c.carrito, c.logistica, c.auditoria)
    c.pagos = PagoWompiService(c.ordenes, c.auditoria, config.WOMPI_PUBLIC_KEY, config.WOMPI_INTEGRITY_SECRET,
                               config.WOMPI_EVENTS_SECRET, config.WOMPI_API_URL, config.APP_BASE_URL, http_get)
    c.reportes = ReporteService(c.ordenes)
    c.silueta = SiluetaService()
    c.productos.sembrar_si_vacio()
    c.auth.asegurar_admin(config.ADMIN_EMAIL, config.ADMIN_PASSWORD)
    return c


def crear_app(config=None, http_get=None):
    config = config or Configuracion()
    ctx = construir_contexto(config, http_get)
    app = Flask(__name__)
    app.config.update(SECRET_KEY=config.SECRET_KEY, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                      SESSION_COOKIE_SECURE=config.SESSION_COOKIE_SECURE, PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
                      MAX_CONTENT_LENGTH=20 * 1024 * 1024)
    app.extensions["hoodiecustom"] = ctx

    for ctrl in (AuthController, TiendaController, ApiController, AdminController):
        ctrl(ctx).registrar(app)

    @app.template_filter("cop")
    def formato_cop(valor):
        return "$" + f"{int(valor):,}".replace(",", ".")

    def csrf_token():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(16)
        return session["csrf"]

    @app.context_processor
    def contexto_global():
        token = session.get("cart_token")
        return {"csrf_token": csrf_token, "sesion": session,
                "carrito_unidades": ctx.carrito.cantidad_total(token) if token else 0}

    @app.before_request
    def proteger_csrf():
        """CSRF para formularios y fetch; el webhook de Wompi se autentica con su firma."""
        if request.method in ("POST", "PUT", "DELETE") and request.endpoint != "api.pago_verificar":
            enviado = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
            if not secrets.compare_digest(str(session.get("csrf", "")), enviado) or not session.get("csrf"):
                abort(400, "Token CSRF invalido. Recarga la pagina.")

    @app.after_request
    def cabeceras(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        return resp

    return app


if __name__ == "__main__":
    crear_app().run(debug=os.environ.get("FLASK_DEBUG") == "1", host="0.0.0.0", port=5000)

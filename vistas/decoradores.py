"""Decoradores de autorizacion (RNF05-RNF07)."""
from functools import wraps

from flask import flash, jsonify, redirect, request, session, url_for


def _es_api():
    return request.path.startswith("/api/")


def login_required(f):
    @wraps(f)
    def envoltura(*args, **kwargs):
        if "usuario_id" not in session:
            if _es_api():
                return jsonify({"error": "Debes iniciar sesion."}), 401
            flash("Inicia sesion para continuar.", "error")
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return f(*args, **kwargs)
    return envoltura


def admin_required(f):
    @wraps(f)
    @login_required
    def envoltura(*args, **kwargs):
        if session.get("rol") != "Administrador":
            if _es_api():
                return jsonify({"error": "Acceso restringido a administradores."}), 403
            flash("Acceso restringido a administradores.", "error")
            return redirect(url_for("tienda.index"))
        return f(*args, **kwargs)
    return envoltura

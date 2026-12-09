import unittest

from werkzeug.security import check_password_hash

from entorno import EntornoBase
from servicios.errores import ErrorNegocio


class PruebasAuth(EntornoBase):
    def test_registro_guarda_hash_y_no_la_contrasena(self):
        u = self.usuario()
        self.assertNotEqual(u.password_hash, "Clave1234")
        self.assertTrue(check_password_hash(u.password_hash, "Clave1234"))
        self.assertEqual(u.rol, "Cliente")

    def test_correo_duplicado_es_rechazado(self):
        self.usuario()
        with self.assertRaises(ErrorNegocio):
            self.usuario()

    def test_contrasena_debil_es_rechazada(self):
        with self.assertRaises(ErrorNegocio):
            self.ctx.auth.registrar("Ana", "a@b.co", "corta", "3001234567", "Calle 1 # 2-3")

    def test_login_correcto_e_incorrecto(self):
        self.usuario()
        self.assertEqual(self.ctx.auth.autenticar("ANA@correo.co", "Clave1234").nombre, "Ana Perez")
        with self.assertRaises(ErrorNegocio):
            self.ctx.auth.autenticar("ana@correo.co", "otra")

    def test_admin_por_defecto_existe_y_audita_login(self):
        admin = self.ctx.auth.autenticar("admin@hoodiecustom.co", "Admin#2025")
        self.assertTrue(admin.es_admin)
        acciones = [l["accion"] for l in self.ctx.auditoria.recientes()]
        self.assertIn("LOGIN", acciones)


if __name__ == "__main__":
    unittest.main()

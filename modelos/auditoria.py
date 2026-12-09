"""Repositorio de la tabla logs_auditoria."""


class AuditoriaRepositorio:
    def __init__(self, bd):
        self.bd = bd

    def insertar(self, usuario_id, accion, detalle, ip):
        self.bd.ejecutar("INSERT INTO logs_auditoria (usuario_id, accion, detalle, ip) VALUES (?, ?, ?, ?)",
                         (usuario_id, accion, detalle, ip))

    def listar(self, limite=100):
        return self.bd.consultar("SELECT * FROM logs_auditoria ORDER BY id DESC LIMIT ?", (limite,))

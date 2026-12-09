"""Registro de acciones criticas (RNF17/RNF18)."""


class AuditoriaService:
    def __init__(self, repo):
        self.repo = repo

    def registrar(self, accion, detalle="", usuario_id=None, ip=None):
        self.repo.insertar(usuario_id, accion, detalle, ip)

    def recientes(self, limite=100):
        return self.repo.listar(limite)

"""Testa bloqueio de exportação para usuário sem permissão. Autor: Ícaro Pontes."""

from turbinas.tests.support import RouteTestBase


class ExportPermissionRouteTest(RouteTestBase):
    def test_exportacao_bloqueia_usuario_sem_permissao(self):
        self.client.cookies["sem_permissao"] = "1"
        resposta = self.client.get("/ativos/turbinas-eolicas/exportar/csv/")
        self.assertEqual(resposta.status_code, 403)

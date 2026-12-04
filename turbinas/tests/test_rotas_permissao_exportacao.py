"""Testa o bloqueio de exportação para usuário sem permissão. Exemplo: o pedido do CSV retorna HTTP 403. Autor: Ícaro Pontes."""

from turbinas.tests.apoio import BaseTesteRotas


class TesteRotasPermissaoExportacao(BaseTesteRotas):
    def test_exportacao_bloqueia_usuario_sem_permissao(self):
        self.client.cookies["sem_permissao"] = "1"
        resposta = self.client.get("/ativos/turbinas-eolicas/exportar/csv/")
        self.assertEqual(resposta.status_code, 403)

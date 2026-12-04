"""Testa colunas e aplicação do filtro na exportação CSV. Autor: Ícaro Pontes."""

from turbinas.tests.support import RouteTestBase


class CsvColumnsRouteTest(RouteTestBase):
    def test_csv_tem_13_colunas_e_exporta_registros_filtrados(self):
        resposta = self.client.get("/ativos/turbinas-eolicas/exportar/csv/?potencia_min=2200000")
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("text/csv", resposta["Content-Type"])
        linhas = resposta.content.decode("utf-8-sig").splitlines()
        self.assertEqual(len(linhas[0].split(";")), 13)
        self.assertIn("TUR-EOL-004", "\n".join(linhas))
        self.assertNotIn("TUR-EOL-001", "\n".join(linhas))

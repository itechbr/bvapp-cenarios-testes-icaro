"""Testa listagem e filtros combinados. Autor: Ícaro Pontes."""

from turbinas.tests.support import RouteTestBase


class ListingAndFiltersRouteTest(RouteTestBase):
    def test_listagem_renderiza_catalogo_e_filtros_combinados(self):
        resposta = self.client.get("/ativos/turbinas-eolicas/", {
            "fabricante": "Vestas", "potencia_min": "2200000",
        })
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Listagem de Turbinas Eólicas")
        self.assertContains(resposta, "TUR-EOL-004")
        self.assertNotContains(resposta, "TUR-EOL-001\"")

"""Testa assinatura PDF e isolamento da ficha individual. Autor: Ícaro Pontes."""

from turbinas.tests.support import RouteTestBase


class PdfExportsRouteTest(RouteTestBase):
    def test_pdf_coletivo_e_individual_tem_assinatura_pdf_e_isola_ativo(self):
        coletivo = self.client.get("/ativos/turbinas-eolicas/exportar/pdf/")
        individual = self.client.get("/ativos/turbinas-eolicas/TUR-EOL-001/exportar/pdf/")
        self.assertTrue(coletivo.content.startswith(b"%PDF"))
        self.assertTrue(individual.content.startswith(b"%PDF"))
        texto = individual.content.decode("latin-1", errors="ignore")
        self.assertIn("TUR-EOL-001", texto)
        self.assertNotIn("TUR-EOL-HIST-002", texto)

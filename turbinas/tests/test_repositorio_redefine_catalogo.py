"""Testa a restauração do catálogo inicial. Exemplo: remove TUR-X-001 e repõe os 25 registros de demonstração. Autor: Ícaro Pontes."""

from turbinas.tests.apoio import BaseTesteRepositorio


class TesteRepositorioRedefineCatalogo(BaseTesteRepositorio):
    def test_reset_restaura_catalogo_inicial(self):
        self.repository.criar({"numero_serie": "TUR-X-001"})
        turbinas = self.repository.resetar()
        self.assertEqual(len(turbinas), 25)
        self.assertIsNone(self.repository.buscar("TUR-X-001"))
        self.assertEqual(self.repository.buscar("TUR-EOL-001")["status"], "Ativo")

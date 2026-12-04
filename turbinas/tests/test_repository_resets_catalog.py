"""Testa o reset do catálogo inicial. Autor: Ícaro Pontes."""

from turbinas.tests.support import RepositoryTestBase


class RepositoryResetsCatalogTest(RepositoryTestBase):
    def test_reset_restaura_catalogo_inicial(self):
        self.repository.criar({"numero_serie": "TUR-X-001"})
        turbinas = self.repository.resetar()
        self.assertEqual(len(turbinas), 25)
        self.assertIsNone(self.repository.buscar("TUR-X-001"))
        self.assertEqual(self.repository.buscar("TUR-EOL-001")["status"], "Ativo")

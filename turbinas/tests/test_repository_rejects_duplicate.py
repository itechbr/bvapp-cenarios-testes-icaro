"""Testa a rejeição de série duplicada no repositório. Autor: Ícaro Pontes."""

from turbinas.tests.support import RepositoryTestBase


class RepositoryRejectsDuplicateTest(RepositoryTestBase):
    def test_rejeita_numero_de_serie_duplicado(self):
        turbina = {"numero_serie": "TUR-X-001"}
        self.repository.criar(turbina)
        with self.assertRaises(ValueError):
            self.repository.criar(turbina)

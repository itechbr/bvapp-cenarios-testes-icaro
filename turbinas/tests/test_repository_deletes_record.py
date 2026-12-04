"""Testa exclusão e retorno de existência. Autor: Ícaro Pontes."""

from turbinas.tests.support import RepositoryTestBase


class RepositoryDeletesRecordTest(RepositoryTestBase):
    def test_exclui_registro_e_retorna_se_foi_encontrado(self):
        self.repository.criar({"numero_serie": "TUR-X-001"})
        self.assertTrue(self.repository.excluir("TUR-X-001"))
        self.assertFalse(self.repository.excluir("TUR-X-001"))
        self.assertIsNone(self.repository.buscar("TUR-X-001"))

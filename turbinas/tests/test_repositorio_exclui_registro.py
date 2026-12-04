"""Testa exclusão e informa se o registro existia. Exemplo: a primeira exclusão retorna verdadeiro e a segunda, falso. Autor: Ícaro Pontes."""

from turbinas.tests.apoio import BaseTesteRepositorio


class TesteRepositorioExcluiRegistro(BaseTesteRepositorio):
    def test_exclui_registro_e_retorna_se_foi_encontrado(self):
        self.repository.criar({"numero_serie": "TUR-X-001"})
        self.assertTrue(self.repository.excluir("TUR-X-001"))
        self.assertFalse(self.repository.excluir("TUR-X-001"))
        self.assertIsNone(self.repository.buscar("TUR-X-001"))

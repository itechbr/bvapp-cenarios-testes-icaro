"""Testa a rejeição de número de série duplicado. Exemplo: não grava duas vezes TUR-X-001. Autor: Ícaro Pontes."""

from turbinas.tests.apoio import BaseTesteRepositorio


class TesteRepositorioRejeitaDuplicidade(BaseTesteRepositorio):
    def test_rejeita_numero_de_serie_duplicado(self):
        turbina = {"numero_serie": "TUR-X-001"}
        self.repository.criar(turbina)
        with self.assertRaises(ValueError):
            self.repository.criar(turbina)

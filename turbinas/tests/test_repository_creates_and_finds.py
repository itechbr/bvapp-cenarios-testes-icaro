"""Testa criação e busca por número de série. Autor: Ícaro Pontes."""

import json

from turbinas.tests.support import RepositoryTestBase


class RepositoryCreatesAndFindsTest(RepositoryTestBase):
    def test_cria_registro_e_busca_por_numero_de_serie(self):
        novo = {"numero_serie": "TUR-X-001", "potencia_nominal": "1500000"}
        self.repository.criar(novo)
        self.assertEqual(self.repository.buscar("TUR-X-001"), novo)
        self.assertIn(novo, json.loads(self.path.read_text(encoding="utf-8")))

"""Testa a leitura de registros JSON existentes. Autor: Ícaro Pontes."""

import json

from turbinas.tests.support import RepositoryTestBase


class RepositoryReadsJsonTest(RepositoryTestBase):
    def test_leitura_preserva_registros_json_existentes(self):
        esperado = [{"numero_serie": "TUR-X-001", "potencia_nominal": "1500000"}]
        self.path.write_text(json.dumps(esperado), encoding="utf-8")
        self.assertEqual(self.repository.listar(), esperado)

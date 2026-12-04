"""Testa a criação do catálogo inicial quando o JSON ainda não existe. Exemplo: gera 25 registros incluindo TUR-EOL-001. Autor: Ícaro Pontes."""

import json

from turbinas.tests.apoio import BaseTesteRepositorio


class TesteRepositorioInicializaCatalogo(BaseTesteRepositorio):
    def test_inicializa_arquivo_com_catalogo_padrao_quando_ausente(self):
        turbinas = self.repository.listar()
        self.assertEqual(len(turbinas), 25)
        self.assertEqual(turbinas[0]["numero_serie"], "TUR-EOL-001")
        self.assertTrue(self.path.exists())
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8"))[0], turbinas[0])

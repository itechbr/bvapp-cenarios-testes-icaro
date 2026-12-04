"""Testes unitários de domínio e persistência. Autor: Ícaro Pontes."""

import json
import tempfile
from pathlib import Path

from django.test import SimpleTestCase

from turbinas.repository import TurbinaRepository


class TurbinaRepositoryTests(SimpleTestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.path = Path(self.temp_dir.name) / "turbinas.json"
        self.repository = TurbinaRepository(self.path)

    def test_inicializa_arquivo_com_catalogo_padrao_quando_ausente(self):
        turbinas = self.repository.listar()

        self.assertEqual(len(turbinas), 25)
        self.assertEqual(turbinas[0]["numero_serie"], "TUR-EOL-001")
        self.assertTrue(self.path.exists())
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8"))[0], turbinas[0])

    def test_leitura_preserva_registros_json_existentes(self):
        esperado = [{"numero_serie": "TUR-X-001", "potencia_nominal": "1500000"}]
        self.path.write_text(json.dumps(esperado), encoding="utf-8")

        self.assertEqual(self.repository.listar(), esperado)

    def test_cria_registro_e_busca_por_numero_de_serie(self):
        novo = {"numero_serie": "TUR-X-001", "potencia_nominal": "1500000"}

        self.repository.criar(novo)

        self.assertEqual(self.repository.buscar("TUR-X-001"), novo)
        self.assertIn(novo, json.loads(self.path.read_text(encoding="utf-8")))

    def test_rejeita_numero_de_serie_duplicado(self):
        turbina = {"numero_serie": "TUR-X-001"}
        self.repository.criar(turbina)

        with self.assertRaises(ValueError):
            self.repository.criar(turbina)

    def test_atualiza_registro_existente_sem_alterar_identificador(self):
        self.repository.criar({"numero_serie": "TUR-X-001", "potencia_nominal": "1500000"})

        atualizada = self.repository.atualizar("TUR-X-001", {"potencia_nominal": "1750000"})

        self.assertEqual(atualizada["numero_serie"], "TUR-X-001")
        self.assertEqual(atualizada["potencia_nominal"], "1750000")
        self.assertIsNone(self.repository.buscar("TUR-X-002"))

    def test_exclui_registro_e_retorna_se_foi_encontrado(self):
        self.repository.criar({"numero_serie": "TUR-X-001"})

        self.assertTrue(self.repository.excluir("TUR-X-001"))
        self.assertFalse(self.repository.excluir("TUR-X-001"))
        self.assertIsNone(self.repository.buscar("TUR-X-001"))

    def test_reset_restaura_catalogo_inicial(self):
        self.repository.criar({"numero_serie": "TUR-X-001"})

        turbinas = self.repository.resetar()

        self.assertEqual(len(turbinas), 25)
        self.assertIsNone(self.repository.buscar("TUR-X-001"))
        self.assertEqual(self.repository.buscar("TUR-EOL-001")["status"], "Ativo")

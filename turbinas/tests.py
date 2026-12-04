"""Testes unitários de domínio e persistência. Autor: Ícaro Pontes."""

import json
import tempfile
from pathlib import Path

from django.test import SimpleTestCase

from turbinas.repository import TurbinaRepository
from turbinas.services import (
    atualizar_turbina,
    excluir_turbina,
    validar_turbina,
)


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


class RegrasDeNegocioTests(SimpleTestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.repository = TurbinaRepository(Path(self.temp_dir.name) / "turbinas.json")
        self.turbina_valida = {
            "numero_serie": "TUR-NOVA-100",
            "potencia_nominal": "2000000",
            "data_compra": "2026-01-10",
            "garantia_compra": "24",
            "data_instalacao": "2026-02-15",
            "garantia_instalacao": "12",
            "data_operacao": "2026-03-01",
            "status": "Ativo",
            "has_historico": False,
        }

    def test_unicidade_verifica_todos_os_registros_persistidos(self):
        self.repository.criar({**self.turbina_valida, "numero_serie": "TUR-CUSTOM-777"})

        with self.assertRaisesMessage(ValueError, "número de série"):
            validar_turbina(
                {**self.turbina_valida, "numero_serie": "TUR-CUSTOM-777"},
                self.repository,
            )

    def test_edicao_preserva_identificador_e_persiste_campos_alterados(self):
        self.repository.criar(self.turbina_valida)

        resultado = atualizar_turbina(
            self.repository, "TUR-NOVA-100", {"potencia_nominal": "2500000", "status": "Em Manutenção"}
        )

        self.assertEqual(resultado["numero_serie"], "TUR-NOVA-100")
        self.assertEqual(self.repository.buscar("TUR-NOVA-100")["potencia_nominal"], "2500000")
        self.assertEqual(self.repository.buscar("TUR-NOVA-100")["status"], "Em Manutenção")

    def test_exclusao_e_bloqueada_quando_ha_historico(self):
        self.repository.criar({**self.turbina_valida, "has_historico": True})

        with self.assertRaisesMessage(ValueError, "histórico"):
            excluir_turbina(self.repository, "TUR-NOVA-100")

        self.assertIsNotNone(self.repository.buscar("TUR-NOVA-100"))

    def test_validacao_rejeita_potencia_nao_positiva_e_datas_inconsistentes(self):
        with self.assertRaisesMessage(ValueError, "potência"):
            validar_turbina({**self.turbina_valida, "potencia_nominal": "0"}, self.repository)

        with self.assertRaisesMessage(ValueError, "cronológica"):
            validar_turbina(
                {**self.turbina_valida, "data_operacao": "2026-01-01"}, self.repository
            )

    def test_validacao_exige_data_e_garantia_em_par(self):
        with self.assertRaisesMessage(ValueError, "garantia"):
            validar_turbina({**self.turbina_valida, "garantia_compra": ""}, self.repository)

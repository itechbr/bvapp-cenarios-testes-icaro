"""Testes unitários de domínio e persistência. Autor: Ícaro Pontes."""

import json
import tempfile
from pathlib import Path

from django.test import SimpleTestCase, TestCase, override_settings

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

        with self.assertRaisesRegex(ValueError, "(?i)número de série"):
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

    def test_validacao_compara_datas_presentes_mesmo_quando_instalacao_foi_omitida(self):
        dados = {
            **self.turbina_valida,
            "data_instalacao": "",
            "garantia_instalacao": "",
            "data_operacao": "2025-12-01",
        }

        with self.assertRaisesRegex(ValueError, "cronológica"):
            validar_turbina(dados, self.repository)

    def test_validacao_exige_data_e_garantia_em_par(self):
        with self.assertRaisesMessage(ValueError, "garantia"):
            validar_turbina({**self.turbina_valida, "garantia_compra": ""}, self.repository)


class RotasEExportacoesTests(TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.settings_override = override_settings(
            TURBINAS_DATA_FILE=Path(self.temp_dir.name) / "turbinas.json"
        )
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.repository = TurbinaRepository(Path(self.temp_dir.name) / "turbinas.json")
        self.repository.resetar()

    def test_listagem_renderiza_catalogo_e_filtros_combinados(self):
        resposta = self.client.get("/ativos/turbinas-eolicas/", {
            "fabricante": "Vestas", "potencia_min": "2200000",
        })

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Listagem de Turbinas Eólicas")
        self.assertContains(resposta, "TUR-EOL-004")
        self.assertNotContains(resposta, "TUR-EOL-001\"")

    def test_csv_tem_13_colunas_e_exporta_registros_filtrados(self):
        resposta = self.client.get(
            "/ativos/turbinas-eolicas/exportar/csv/?potencia_min=2200000"
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertIn("text/csv", resposta["Content-Type"])
        linhas = resposta.content.decode("utf-8-sig").splitlines()
        self.assertEqual(len(linhas[0].split(";")), 13)
        self.assertIn("TUR-EOL-004", "\n".join(linhas))
        self.assertNotIn("TUR-EOL-001", "\n".join(linhas))

    def test_pdf_coletivo_e_individual_tem_assinatura_pdf_e_isola_ativo(self):
        coletivo = self.client.get("/ativos/turbinas-eolicas/exportar/pdf/")
        individual = self.client.get(
            "/ativos/turbinas-eolicas/TUR-EOL-001/exportar/pdf/"
        )

        self.assertTrue(coletivo.content.startswith(b"%PDF"))
        self.assertTrue(individual.content.startswith(b"%PDF"))
        texto = individual.content.decode("latin-1", errors="ignore")
        self.assertIn("TUR-EOL-001", texto)
        self.assertNotIn("TUR-EOL-HIST-002", texto)

    def test_exportacao_bloqueia_usuario_sem_permissao(self):
        self.client.cookies["sem_permissao"] = "1"

        resposta = self.client.get("/ativos/turbinas-eolicas/exportar/csv/")

        self.assertEqual(resposta.status_code, 403)

    def test_criacao_e_edicao_persistem_e_serie_duplicada_e_rejeitada(self):
        url_nova = "/ativos/turbinas-eolicas/nova/"
        dados = {
            "numero_serie": "TUR-UNIT-900", "potencia_nominal": "2000000",
            "inversor": "INV-001", "modelo": "Vestas V150",
            "fornecedor": "Vestas do Brasil", "fabricante": "Vestas Wind Systems",
            "data_compra": "2026-01-10", "garantia_compra": "24",
            "data_instalacao": "2026-02-15", "garantia_instalacao": "12",
            "data_operacao": "2026-03-01", "status": "Ativo",
        }
        criada = self.client.post(url_nova, dados)
        duplicada = self.client.post(url_nova, dados)
        editada = self.client.post(
            "/ativos/turbinas-eolicas/TUR-UNIT-900/editar/",
            {**dados, "potencia_nominal": "2500000"},
        )

        self.assertEqual(criada.status_code, 302)
        self.assertEqual(duplicada.status_code, 200)
        self.assertEqual(editada.status_code, 302)
        self.assertEqual(self.repository.buscar("TUR-UNIT-900")["potencia_nominal"], "2500000")

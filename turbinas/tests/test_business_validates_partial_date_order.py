"""Testa cronologia com datas intermediárias ausentes. Autor: Ícaro Pontes."""

from turbinas.services import validar_turbina
from turbinas.tests.support import BusinessTestBase


class PartialDateOrderValidationTest(BusinessTestBase):
    def test_validacao_compara_datas_presentes_mesmo_quando_instalacao_foi_omitida(self):
        dados = {
            **self.turbina_valida,
            "data_instalacao": "",
            "garantia_instalacao": "",
            "data_operacao": "2025-12-01",
        }
        with self.assertRaisesRegex(ValueError, "cronológica"):
            validar_turbina(dados, self.repository)

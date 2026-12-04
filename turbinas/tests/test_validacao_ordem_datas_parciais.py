"""Testa a ordem cronológica quando falta uma data intermediária. Exemplo: rejeita operação antes da compra sem data de instalação. Autor: Ícaro Pontes."""

from turbinas.services import validar_turbina
from turbinas.tests.apoio import BaseTesteRegraNegocio


class TesteValidacaoOrdemDatasParciais(BaseTesteRegraNegocio):
    def test_validacao_compara_datas_presentes_mesmo_quando_instalacao_foi_omitida(self):
        dados = {
            **self.turbina_valida,
            "data_instalacao": "",
            "garantia_instalacao": "",
            "data_operacao": "2025-12-01",
        }
        with self.assertRaisesRegex(ValueError, "cronológica"):
            validar_turbina(dados, self.repository)

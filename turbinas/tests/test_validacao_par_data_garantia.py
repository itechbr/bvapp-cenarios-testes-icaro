"""Testa que data e garantia sejam informadas em par. Exemplo: rejeita data de compra sem prazo de garantia. Autor: Ícaro Pontes."""

from turbinas.services import validar_turbina
from turbinas.tests.apoio import BaseTesteRegraNegocio


class TesteValidacaoParDataGarantia(BaseTesteRegraNegocio):
    def test_validacao_exige_data_e_garantia_em_par(self):
        with self.assertRaisesMessage(ValueError, "garantia"):
            validar_turbina({**self.turbina_valida, "garantia_compra": ""}, self.repository)

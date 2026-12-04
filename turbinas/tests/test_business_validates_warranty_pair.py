"""Testa obrigatoriedade do par data e garantia. Autor: Ícaro Pontes."""

from turbinas.services import validar_turbina
from turbinas.tests.support import BusinessTestBase


class WarrantyPairValidationTest(BusinessTestBase):
    def test_validacao_exige_data_e_garantia_em_par(self):
        with self.assertRaisesMessage(ValueError, "garantia"):
            validar_turbina({**self.turbina_valida, "garantia_compra": ""}, self.repository)

"""Testa potência positiva e cronologia entre datas. Autor: Ícaro Pontes."""

from turbinas.services import validar_turbina
from turbinas.tests.support import BusinessTestBase


class PowerAndDatesValidationTest(BusinessTestBase):
    def test_validacao_rejeita_potencia_nao_positiva_e_datas_inconsistentes(self):
        with self.assertRaisesMessage(ValueError, "potência"):
            validar_turbina({**self.turbina_valida, "potencia_nominal": "0"}, self.repository)
        with self.assertRaisesMessage(ValueError, "cronológica"):
            validar_turbina(
                {**self.turbina_valida, "data_operacao": "2026-01-01"}, self.repository
            )

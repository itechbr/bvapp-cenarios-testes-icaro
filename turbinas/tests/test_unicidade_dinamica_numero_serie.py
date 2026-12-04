"""Testa unicidade dinâmica consultando o JSON. Exemplo: rejeita TUR-CUSTOM-777 já cadastrado. Autor: Ícaro Pontes."""

from turbinas.services import validar_turbina
from turbinas.tests.apoio import BaseTesteRegraNegocio


class TesteUnicidadeDinamicaNumeroSerie(BaseTesteRegraNegocio):
    def test_unicidade_verifica_todos_os_registros_persistidos(self):
        self.repository.criar({**self.turbina_valida, "numero_serie": "TUR-CUSTOM-777"})
        with self.assertRaisesRegex(ValueError, "(?i)número de série"):
            validar_turbina(
                {**self.turbina_valida, "numero_serie": "TUR-CUSTOM-777"},
                self.repository,
            )

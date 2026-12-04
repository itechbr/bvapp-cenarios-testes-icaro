"""Testa persistência dos campos após edição. Autor: Ícaro Pontes."""

from turbinas.services import atualizar_turbina
from turbinas.tests.support import BusinessTestBase


class EditPersistsFieldsTest(BusinessTestBase):
    def test_edicao_preserva_identificador_e_persiste_campos_alterados(self):
        self.repository.criar(self.turbina_valida)
        resultado = atualizar_turbina(
            self.repository, "TUR-NOVA-100", {"potencia_nominal": "2500000", "status": "Em Manutenção"}
        )
        self.assertEqual(resultado["numero_serie"], "TUR-NOVA-100")
        self.assertEqual(self.repository.buscar("TUR-NOVA-100")["potencia_nominal"], "2500000")
        self.assertEqual(self.repository.buscar("TUR-NOVA-100")["status"], "Em Manutenção")

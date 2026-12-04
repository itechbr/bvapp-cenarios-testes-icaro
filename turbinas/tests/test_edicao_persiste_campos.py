"""Testa a persistência de campos após edição. Exemplo: salva potência de 2.500.000 W e mantém a série. Autor: Ícaro Pontes."""

from turbinas.services import atualizar_turbina
from turbinas.tests.apoio import BaseTesteRegraNegocio


class TesteEdicaoPersisteCampos(BaseTesteRegraNegocio):
    def test_edicao_preserva_identificador_e_persiste_campos_alterados(self):
        self.repository.criar(self.turbina_valida)
        resultado = atualizar_turbina(
            self.repository, "TUR-NOVA-100", {"potencia_nominal": "2500000", "status": "Em Manutenção"}
        )
        self.assertEqual(resultado["numero_serie"], "TUR-NOVA-100")
        self.assertEqual(self.repository.buscar("TUR-NOVA-100")["potencia_nominal"], "2500000")
        self.assertEqual(self.repository.buscar("TUR-NOVA-100")["status"], "Em Manutenção")

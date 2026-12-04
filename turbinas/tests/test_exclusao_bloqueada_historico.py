"""Testa bloqueio de exclusão com histórico. Exemplo: conserva a turbina quando há manutenção vinculada. Autor: Ícaro Pontes."""

from turbinas.services import excluir_turbina
from turbinas.tests.apoio import BaseTesteRegraNegocio


class TesteExclusaoComHistoricoBloqueada(BaseTesteRegraNegocio):
    def test_exclusao_e_bloqueada_quando_ha_historico(self):
        self.repository.criar({**self.turbina_valida, "has_historico": True})
        with self.assertRaisesMessage(ValueError, "histórico"):
            excluir_turbina(self.repository, "TUR-NOVA-100")
        self.assertIsNotNone(self.repository.buscar("TUR-NOVA-100"))

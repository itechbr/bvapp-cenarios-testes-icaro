"""Testa a atualização sem trocar o identificador do registro. Exemplo: altera a potência de TUR-X-001 mantendo sua série. Autor: Ícaro Pontes."""

from turbinas.tests.apoio import BaseTesteRepositorio


class TesteRepositorioAtualizaRegistro(BaseTesteRepositorio):
    def test_atualiza_registro_existente_sem_alterar_identificador(self):
        self.repository.criar({"numero_serie": "TUR-X-001", "potencia_nominal": "1500000"})
        atualizada = self.repository.atualizar("TUR-X-001", {"potencia_nominal": "1750000"})
        self.assertEqual(atualizada["numero_serie"], "TUR-X-001")
        self.assertEqual(atualizada["potencia_nominal"], "1750000")
        self.assertIsNone(self.repository.buscar("TUR-X-002"))

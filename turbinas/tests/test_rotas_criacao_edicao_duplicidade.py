"""Testa inclusão, rejeição de duplicidade e edição pelas rotas. Exemplo: cria TUR-UNIT-900, rejeita repeti-la e salva nova potência. Autor: Ícaro Pontes."""

from turbinas.tests.apoio import BaseTesteRotas


class TesteRotasCriacaoEdicaoDuplicidade(BaseTesteRotas):
    def test_criacao_e_edicao_persistem_e_serie_duplicada_e_rejeitada(self):
        url_nova = "/ativos/turbinas-eolicas/nova/"
        dados = {
            "numero_serie": "TUR-UNIT-900", "potencia_nominal": "2000000",
            "inversor": "INV-001", "modelo": "Vestas V150",
            "fornecedor": "Vestas do Brasil", "fabricante": "Vestas Wind Systems",
            "data_compra": "2026-01-10", "garantia_compra": "24",
            "data_instalacao": "2026-02-15", "garantia_instalacao": "12",
            "data_operacao": "2026-03-01", "status": "Ativo",
        }
        criada = self.client.post(url_nova, dados)
        duplicada = self.client.post(url_nova, dados)
        editada = self.client.post(
            "/ativos/turbinas-eolicas/TUR-UNIT-900/editar/",
            {**dados, "potencia_nominal": "2500000"},
        )
        self.assertEqual(criada.status_code, 302)
        self.assertEqual(duplicada.status_code, 200)
        self.assertEqual(editada.status_code, 302)
        self.assertEqual(self.repository.buscar("TUR-UNIT-900")["potencia_nominal"], "2500000")

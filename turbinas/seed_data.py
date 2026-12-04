"""Dados determinísticos de demonstração para desenvolvimento e testes."""


def _turbina_padrao(numero_serie, *, status="Ativo", historico=False, **overrides):
    turbina = {
        "numero_serie": numero_serie,
        "potencia_nominal": "2000000",
        "rotor": "150 m (3 pas)",
        "torre": "120 m (Aco tubular)",
        "inversor": "INV-001",
        "usina": "Usina Serra do Mel",
        "modelo": "Vestas V150",
        "fornecedor": "Vestas do Brasil",
        "fabricante": "Vestas Wind Systems",
        "posse": "Própria",
        "data_compra": "2026-01-10",
        "garantia_compra": "24",
        "data_instalacao": "2026-02-15",
        "garantia_instalacao": "12",
        "data_operacao": "2026-03-01",
        "status": status,
        "has_historico": historico,
        "historico_operacional": [],
        "cooperados": [],
    }
    if historico:
        turbina["historico_operacional"] = [
            "OS-2025-104 | Manutencao Preventiva de Caixa Multiplicadora | Concluida",
            "OS-2026-019 | Inspecao Termografica de Gerador e Pas | Concluida",
        ]
        turbina["cooperados"] = [
            "Cooperativa Eolica Potiguar Ltda (Cota: 60%)",
            "Consorcio Energia Limpa do Nordeste (Cota: 40%)",
        ]
    turbina.update(overrides)
    return turbina


def catalogo_inicial():
    """Retorna cópias novas dos 25 registros usados na demonstração."""
    registros = [
        _turbina_padrao("TUR-EOL-001"),
        _turbina_padrao(
            "TUR-EOL-HIST-002", potencia_nominal="1800000", posse="Cooperativa",
            historico=True, data_compra="2025-01-10", data_instalacao="2025-02-15",
            data_operacao="2025-03-01",
        ),
        _turbina_padrao("TUR-EOL-JA-CADASTRADO"),
    ]
    for indice in range(3, 25):
        registros.append(_turbina_padrao(
            f"TUR-EOL-{indice:03d}",
            potencia_nominal="2200000" if indice % 2 == 0 else "2000000",
            data_compra="2026-01-15", data_instalacao="2026-02-20", data_operacao="2026-03-05",
        ))
    return registros

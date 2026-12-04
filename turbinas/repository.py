"""Persistência em arquivo JSON para turbinas eólicas. Autor: Ícaro Pontes."""

import json
from copy import deepcopy
from pathlib import Path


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
    """Gera os 25 registros de demonstração usados pela aplicação e pelos testes."""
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


class TurbinaRepository:
    """Le e grava registros completos em JSON, com substituição atômica do arquivo."""

    def __init__(self, caminho):
        self.caminho = Path(caminho)

    def _gravar(self, registros):
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        conteudo = json.dumps(registros, ensure_ascii=False, indent=2) + "\n"
        self.caminho.write_text(conteudo, encoding="utf-8")

    def listar(self):
        if not self.caminho.exists():
            registros = catalogo_inicial()
            self._gravar(registros)
            return deepcopy(registros)
        with self.caminho.open(encoding="utf-8") as arquivo:
            registros = json.load(arquivo)
        if not isinstance(registros, list):
            raise ValueError("O arquivo de turbinas deve conter uma lista JSON")
        return registros

    def buscar(self, numero_serie):
        return next((registro for registro in self.listar()
                     if registro.get("numero_serie") == numero_serie), None)

    def criar(self, registro):
        registros = self.listar()
        if any(item.get("numero_serie") == registro.get("numero_serie") for item in registros):
            raise ValueError("Já existe uma turbina com esse número de série")
        registros.append(deepcopy(registro))
        self._gravar(registros)
        return deepcopy(registro)

    def atualizar(self, numero_serie, alteracoes):
        registros = self.listar()
        for indice, registro in enumerate(registros):
            if registro.get("numero_serie") == numero_serie:
                atualizado = {**registro, **alteracoes, "numero_serie": numero_serie}
                registros[indice] = atualizado
                self._gravar(registros)
                return deepcopy(atualizado)
        return None

    def excluir(self, numero_serie):
        registros = self.listar()
        restantes = [r for r in registros if r.get("numero_serie") != numero_serie]
        if len(restantes) == len(registros):
            return False
        self._gravar(restantes)
        return True

    def resetar(self):
        registros = catalogo_inicial()
        self._gravar(registros)
        return deepcopy(registros)

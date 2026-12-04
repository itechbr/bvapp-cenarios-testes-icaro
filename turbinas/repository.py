"""Persistência em arquivo JSON para turbinas eólicas. Autor: Ícaro Pontes."""

import json
from copy import deepcopy
from pathlib import Path

from turbinas.seed_data import catalogo_inicial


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

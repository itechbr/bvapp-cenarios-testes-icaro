"""Regras de negócio para operações de turbinas eólicas. Autor: Ícaro Pontes."""

from turbinas.validators import validar_turbina


def atualizar_turbina(repositorio, numero_serie, alteracoes):
    original = repositorio.buscar(numero_serie)
    if original is None:
        return None
    dados = {**original, **alteracoes, "numero_serie": numero_serie}
    validar_turbina(dados, repositorio, numero_serie_atual=numero_serie)
    return repositorio.atualizar(numero_serie, dados)


def excluir_turbina(repositorio, numero_serie):
    turbina = repositorio.buscar(numero_serie)
    if turbina is None:
        return False
    if turbina.get("has_historico") or turbina.get("historico_operacional"):
        raise ValueError("A turbina possui histórico e não pode ser excluída")
    return repositorio.excluir(numero_serie)

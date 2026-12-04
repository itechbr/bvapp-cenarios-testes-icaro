"""Regras de negócio para operações de turbinas eólicas. Autor: Ícaro Pontes."""

from datetime import date


def validar_turbina(dados, repositorio, numero_serie_atual=None):
    numero_serie = str(dados.get("numero_serie", "")).strip()
    if not numero_serie:
        raise ValueError("O número de série é obrigatório")
    existente = repositorio.buscar(numero_serie)
    if existente and numero_serie != numero_serie_atual:
        raise ValueError("Já existe uma turbina com esse número de série")

    try:
        potencia = float(dados.get("potencia_nominal", 0))
    except (TypeError, ValueError):
        potencia = 0
    if potencia <= 0:
        raise ValueError("A potência nominal deve ser maior que zero")

    datas = []
    for campo in ("data_compra", "data_instalacao", "data_operacao"):
        valor = str(dados.get(campo, "")).strip()
        datas.append(date.fromisoformat(valor) if valor else None)
    compra, instalacao, operacao = datas
    if compra and instalacao and compra > instalacao:
        raise ValueError("A ordem cronológica das datas é inválida")
    if instalacao and operacao and instalacao > operacao:
        raise ValueError("A ordem cronológica das datas é inválida")

    for campo_data, campo_garantia in (
        ("data_compra", "garantia_compra"),
        ("data_instalacao", "garantia_instalacao"),
    ):
        tem_data = bool(str(dados.get(campo_data, "")).strip())
        tem_garantia = bool(str(dados.get(campo_garantia, "")).strip())
        if tem_data != tem_garantia:
            raise ValueError("Data e garantia devem ser informadas em conjunto")
        if tem_garantia and int(dados[campo_garantia]) <= 0:
            raise ValueError("O prazo de garantia deve ser maior que zero")
    return True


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

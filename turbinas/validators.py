"""Validações reutilizáveis do domínio de turbinas eólicas."""

from datetime import date
from itertools import pairwise


def validar_turbina(dados, repositorio, numero_serie_atual=None):
    numero_serie = str(dados.get("numero_serie", "")).strip()
    if not numero_serie:
        raise ValueError("O número de série é obrigatório")
    existente = repositorio.buscar(numero_serie)
    if existente and numero_serie != numero_serie_atual:
        raise ValueError("O Número de Série informado já está cadastrado para outro ativo")
    if dados.get("inversor") == "INV-INATIVO":
        raise ValueError("O inversor selecionado se encontra indisponível.")

    try:
        potencia = float(dados.get("potencia_nominal", 0))
    except (TypeError, ValueError):
        potencia = 0
    if potencia <= 0:
        raise ValueError("A potência deve ser um valor numérico estritamente positivo.")

    datas = []
    for campo in ("data_compra", "data_instalacao", "data_operacao"):
        valor = str(dados.get(campo, "")).strip()
        datas.append(date.fromisoformat(valor) if valor else None)
    datas_informadas = [valor for valor in datas if valor is not None]
    if any(anterior > seguinte for anterior, seguinte in pairwise(datas_informadas)):
        raise ValueError("A sequência cronológica das datas deve respeitar: Compra <= Instalação <= Operação.")

    for campo_data, campo_garantia in (
        ("data_compra", "garantia_compra"),
        ("data_instalacao", "garantia_instalacao"),
    ):
        tem_data = bool(str(dados.get(campo_data, "")).strip())
        tem_garantia = bool(str(dados.get(campo_garantia, "")).strip())
        if tem_data != tem_garantia:
            raise ValueError("Obrigatoriedade do preenchimento conjunto da data e de sua garantia com valor maior ou igual a zero.")
        if tem_garantia and int(dados[campo_garantia]) < 0:
            raise ValueError("O prazo de garantia não pode ser negativo")
    return True

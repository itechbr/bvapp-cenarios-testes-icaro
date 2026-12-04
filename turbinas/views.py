"""Views Django do módulo de gestão de turbinas. Autor: Ícaro Pontes."""

from datetime import datetime

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse

from turbinas.repository import TurbinaRepository
from turbinas.reports import csv_filtrado, pdf_coletivo, pdf_individual
from turbinas.services import atualizar_turbina, excluir_turbina, validar_turbina


def repositorio():
    return TurbinaRepository(settings.TURBINAS_DATA_FILE)


def sem_permissao(request):
    return request.COOKIES.get("sem_permissao") == "1"


def _filtrar(request):
    filtros = {chave: request.GET.get(chave, "").strip() for chave in (
        "busca", "status", "usina", "fabricante", "data_instalacao_inicio",
        "data_instalacao_fim", "potencia_min",
    )}
    registros = repositorio().listar()
    resultado = []
    for turbina in registros:
        if filtros["busca"] and filtros["busca"].lower() not in (
            turbina.get("numero_serie", "") + " " + turbina.get("modelo", "")
        ).lower():
            continue
        if filtros["status"] and turbina.get("status") != filtros["status"]:
            continue
        if filtros["usina"] and filtros["usina"].lower() not in turbina.get("usina", "").lower():
            continue
        if filtros["fabricante"] and filtros["fabricante"].lower() not in turbina.get("fabricante", "").lower():
            continue
        data = turbina.get("data_instalacao", "")
        if filtros["data_instalacao_inicio"] and data < filtros["data_instalacao_inicio"]:
            continue
        if filtros["data_instalacao_fim"] and data > filtros["data_instalacao_fim"]:
            continue
        if filtros["potencia_min"]:
            try:
                if float(turbina.get("potencia_nominal", 0)) < float(filtros["potencia_min"]):
                    continue
            except ValueError:
                continue
        resultado.append(turbina)
    return resultado, filtros


def _erro(request, mensagem, status=200, template="turbinas/mensagem.html"):
    return render(request, template, {"mensagem": mensagem}, status=status)


def home(request):
    return redirect("turbinas:listagem")


def login(request):
    if request.method == "POST":
        response = redirect("turbinas:listagem")
        response.set_cookie("sem_permissao", "1" if request.POST.get("username") == "usuario_sem_permissao" else "0", path="/")
        return response
    return render(request, "turbinas/login.html")


def logout(request):
    response = redirect("turbinas:listagem")
    response.set_cookie("sem_permissao", "0", path="/")
    return response


def reset(request):
    repositorio().resetar()
    return HttpResponse("Base reiniciada")


def listagem(request):
    turbinas, filtros = _filtrar(request)
    pagina = max(1, int(request.GET.get("pagina", "1") or 1))
    inicio = (pagina - 1) * 10
    contexto = {
        "turbinas": turbinas[inicio:inicio + 10], "filtros": filtros,
        "pagina": pagina, "total": len(turbinas),
        "total_paginas": max(1, (len(turbinas) + 9) // 10),
        "mensagem_sucesso": request.GET.get("msg_sucesso", ""),
    }
    return render(request, "turbinas/listagem.html", contexto)


def formulario(request, serie=None):
    if sem_permissao(request):
        return _erro(request, "403 Forbidden: acesso negado por falta de permissão.", 403)
    editar = serie is not None
    repo = repositorio()
    existente = repo.buscar(serie) if editar else None
    if editar and existente is None:
        return _erro(request, "Turbina não encontrada", 404)
    dados = dict(existente or {})
    erros = {}
    if request.method == "POST":
        dados.update({chave: request.POST.get(chave, "").strip() for chave in (
            "numero_serie", "potencia_nominal", "inversor", "modelo", "fornecedor",
            "fabricante", "data_compra", "garantia_compra", "data_instalacao",
            "garantia_instalacao", "data_operacao", "status",
        )})
        if editar:
            dados["numero_serie"] = serie
        dados.setdefault("usina", "Usina Serra do Mel")
        dados.setdefault("posse", "Própria")
        if not dados.get("numero_serie"):
            erros["numero_serie"] = "Campo obrigatório"
        for campo in ("potencia_nominal", "inversor", "modelo", "fornecedor"):
            if not dados.get(campo):
                erros[campo] = "Campo obrigatório"
        if erros and "geral" not in erros:
            erros["geral"] = "Preencha todos os campos obrigatórios."
        try:
            validar_turbina(dados, repo, numero_serie_atual=serie if editar else None)
        except (ValueError, TypeError) as exc:
            erros.setdefault("geral", str(exc))
        if not erros:
            if editar:
                atualizar_turbina(repo, serie, dados)
                mensagem = "Dados da turbina eólica atualizados com sucesso"
            else:
                try:
                    repo.criar(dados)
                except ValueError as exc:
                    erros["numero_serie"] = str(exc)
                mensagem = "Turbina eólica cadastrada com sucesso"
            if not erros:
                return redirect(f"{reverse('turbinas:listagem')}?msg_sucesso={mensagem}")
    return render(request, "turbinas/formulario.html", {
        "dados": dados, "erros": erros, "editar": editar,
    })


def detalhes(request, serie):
    turbina = repositorio().buscar(serie)
    if not turbina:
        return _erro(request, "Turbina não encontrada", 404)
    return render(request, "turbinas/detalhes.html", {"turbina": turbina})


def exportar_csv(request):
    if sem_permissao(request):
        return _erro(request, "Acesso negado: usuário sem permissão para exportar relatórios.", 403)
    if request.GET.get("simular_falha") == "1":
        return _erro(request, "Falha na obtenção do arquivo. Por favor, tente novamente.", 503)
    turbinas, _ = _filtrar(request)
    if not turbinas:
        return _erro(request, "Não existem registros para exportação com os filtros aplicados")
    response = HttpResponse("\ufeff" + csv_filtrado(turbinas), content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f"attachment; filename=turbinas_eolicas_{datetime.now():%Y%m%d_%H%M%S}.csv"
    return response


def exportar_pdf(request):
    if sem_permissao(request):
        return _erro(request, "Acesso negado: usuário sem permissão para exportar relatórios.", 403)
    if request.GET.get("simular_falha") == "1":
        return _erro(request, "Falha na obtenção do arquivo. Por favor, tente novamente.", 503)
    turbinas, filtros = _filtrar(request)
    if not turbinas:
        return _erro(request, "Não existem registros para exportação com os filtros aplicados")
    return _pdf_response(pdf_coletivo(turbinas, filtros), f"relatorio_turbinas_eolicas_{datetime.now():%Y%m%d_%H%M%S}.pdf")


def exportar_ficha_individual_pdf(request, serie):
    if sem_permissao(request):
        return _erro(request, "Acesso negado: usuário sem permissão para exportar fichas individuais.", 403)
    turbina = repositorio().buscar(serie)
    if not turbina:
        return _erro(request, "O ativo solicitado não foi encontrado ou está indisponível para exportação", 404)
    return _pdf_response(pdf_individual(turbina), f"ficha_tecnica_{serie}.pdf")


def _pdf_response(content, filename):
    response = HttpResponse(content, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


def excluir(request, serie):
    if sem_permissao(request):
        return HttpResponse("403 Forbidden", status=403)
    if request.method == "POST":
        try:
            excluir_turbina(repositorio(), serie)
            return redirect("turbinas:listagem")
        except ValueError as exc:
            return _erro(request, str(exc), 409)
    return HttpResponse(status=405)


def alterar_status(request, serie):
    if sem_permissao(request):
        return HttpResponse("403 Forbidden", status=403)
    if request.method != "POST":
        return HttpResponse(status=405)
    turbina = repositorio().buscar(serie)
    if not turbina:
        return HttpResponse(status=404)
    status = request.POST.get("status") or ("Em Manutenção" if turbina["status"] == "Ativo" else "Ativo")
    turbina["status"] = status
    repositorio().atualizar(serie, turbina)
    return HttpResponse(status=204)

import csv
import io
import math
import os
import sys
import urllib.parse
from datetime import datetime
from flask import Flask, request, redirect, make_response

app = Flask(__name__)

BASE_DEFAULT_TURBINAS = [
    {
        "numero_serie": "TUR-EOL-001",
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
        "status": "Ativo",
        "has_historico": False,
        "historico_operacional": [],
        "cooperados": [],
    },
    {
        "numero_serie": "TUR-EOL-HIST-002",
        "potencia_nominal": "1800000",
        "rotor": "136 m (3 pas)",
        "torre": "105 m (Concreto protendido)",
        "inversor": "INV-001",
        "usina": "Usina Serra do Mel",
        "modelo": "Vestas V150",
        "fornecedor": "Vestas do Brasil",
        "fabricante": "Vestas Wind Systems",
        "posse": "Cooperativa",
        "data_compra": "2025-01-10",
        "garantia_compra": "24",
        "data_instalacao": "2025-02-15",
        "garantia_instalacao": "12",
        "data_operacao": "2025-03-01",
        "status": "Ativo",
        "has_historico": True,
        "historico_operacional": [
            "OS-2025-104 | Manutencao Preventiva de Caixa Multiplicadora | Concluida",
            "OS-2026-019 | Inspecao Termografica de Gerador e Pas | Concluida",
        ],
        "cooperados": [
            "Cooperativa Eolica Potiguar Ltda (Cota: 60%)",
            "Consorcio Energia Limpa do Nordeste (Cota: 40%)",
        ],
    },
    {
        "numero_serie": "TUR-EOL-JA-CADASTRADO",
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
        "status": "Ativo",
        "has_historico": False,
        "historico_operacional": [],
        "cooperados": [],
    },
]

# Completa até 25 turbinas ativas na Usina Serra do Mel (3 páginas de 10 registros)
DEFAULT_TURBINAS = list(BASE_DEFAULT_TURBINAS)
for idx in range(3, 25):
    DEFAULT_TURBINAS.append({
        "numero_serie": f"TUR-EOL-{idx:03d}",
        "potencia_nominal": "2200000" if idx % 2 == 0 else "2000000",
        "rotor": "150 m (3 pas)",
        "torre": "120 m (Aco tubular)",
        "inversor": "INV-001",
        "usina": "Usina Serra do Mel",
        "modelo": "Vestas V150",
        "fornecedor": "Vestas do Brasil",
        "fabricante": "Vestas Wind Systems",
        "posse": "Própria",
        "data_compra": "2026-01-15",
        "garantia_compra": "24",
        "data_instalacao": "2026-02-20",
        "garantia_instalacao": "12",
        "data_operacao": "2026-03-05",
        "status": "Ativo",
        "has_historico": False,
        "historico_operacional": [],
        "cooperados": [],
    })

DATABASE = {"turbinas": [dict(t) for t in DEFAULT_TURBINAS]}


def reset_db_if_needed():
    if not any(t["numero_serie"] == "TUR-EOL-001" for t in DATABASE["turbinas"]):
        DATABASE["turbinas"].insert(0, dict(DEFAULT_TURBINAS[0]))
    for t in DATABASE["turbinas"]:
        if t["numero_serie"] == "TUR-EOL-001":
            if t["status"] == "Inativo":
                t["status"] = "Ativo"


HTML_HEADER = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>BVapp - Gestão de Ativos</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f8f9fa; }
        .container { max-width: 1100px; margin: auto; background: white; padding: 25px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .alert-success { background: #d4edda; color: #155724; padding: 12px; border-radius: 4px; margin-bottom: 15px; border: 1px solid #c3e6cb; }
        .alert-danger { background: #f8d7da; color: #721c24; padding: 12px; border-radius: 4px; margin-bottom: 15px; border: 1px solid #f5c6cb; }
        .alert-warning { background: #fff3cd; color: #856404; padding: 12px; border-radius: 4px; margin-bottom: 15px; border: 1px solid #ffeeba; }
        .is-invalid { border-color: #dc3545 !important; background-color: #fff8f8; }
        .invalid-feedback { color: #dc3545; font-size: 0.875rem; margin-top: 4px; display: block; }
        table { width: 100%; border-collapse: collapse; margin-top: 15px; }
        th, td { border: 1px solid #dee2e6; padding: 10px; text-align: left; }
        th { background: #e9ecef; }
        .form-group { margin-bottom: 15px; }
        label { display: block; font-weight: bold; margin-bottom: 5px; }
        input, select { width: 100%; padding: 8px; box-sizing: border-box; border: 1px solid #ced4da; border-radius: 4px; }
        .btn { padding: 8px 14px; border: none; border-radius: 4px; cursor: pointer; text-decoration: none; display: inline-block; font-size: 14px; }
        .btn-primary { background: #007bff; color: white; }
        .btn-success { background: #28a745; color: white; }
        .btn-danger { background: #dc3545; color: white; }
        .btn-warning { background: #ffc107; color: black; }
        .btn-secondary { background: #6c757d; color: white; }
        .btn-info { background: #17a2b8; color: white; }
        .btn.disabled, .btn[disabled] { opacity: 0.65; pointer-events: none; cursor: not-allowed; }
        .modal { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); }
        .modal-content { background: white; width: 450px; margin: 15% auto; padding: 20px; border-radius: 8px; }
        .pagination { display: flex; list-style: none; padding: 0; margin-top: 15px; }
        .pagination li { margin-right: 5px; }
        .pagination a { padding: 6px 12px; border: 1px solid #dee2e6; text-decoration: none; color: #007bff; }
        .filtros-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 10px; }
    </style>
</head>
<body>
<div class="container">
"""

HTML_FOOTER = """
</div>
</body>
</html>
"""


def _is_sem_permissao():
    return request.cookies.get("sem_permissao") == "1"


def _obter_parametros_filtro():
    return {
        "busca": request.args.get("busca", "").strip(),
        "status": request.args.get("status", "").strip(),
        "usina": request.args.get("usina", "").strip(),
        "fabricante": request.args.get("fabricante", "").strip(),
        "data_instalacao_inicio": request.args.get("data_instalacao_inicio", "").strip(),
        "data_instalacao_fim": request.args.get("data_instalacao_fim", "").strip(),
        "potencia_min": request.args.get("potencia_min", "").strip(),
    }


def _filtrar_turbinas():
    filtros = _obter_parametros_filtro()
    lista = list(DATABASE["turbinas"])

    if filtros["busca"]:
        termo = filtros["busca"].lower()
        lista = [
            t for t in lista
            if termo in t["numero_serie"].lower() or termo in t["modelo"].lower()
        ]

    if filtros["status"]:
        lista = [t for t in lista if t["status"].lower() == filtros["status"].lower()]

    if filtros["usina"]:
        lista = [t for t in lista if filtros["usina"].lower() in t["usina"].lower()]

    if filtros["fabricante"]:
        lista = [t for t in lista if filtros["fabricante"].lower() in t["fabricante"].lower()]

    if filtros["data_instalacao_inicio"]:
        lista = [
            t for t in lista
            if t.get("data_instalacao") and t["data_instalacao"] >= filtros["data_instalacao_inicio"]
        ]

    if filtros["data_instalacao_fim"]:
        lista = [
            t for t in lista
            if t.get("data_instalacao") and t["data_instalacao"] <= filtros["data_instalacao_fim"]
        ]

    if filtros["potencia_min"]:
        try:
            pot_min = float(filtros["potencia_min"])
            lista = [t for t in lista if float(t.get("potencia_nominal", 0)) >= pot_min]
        except ValueError:
            pass

    return lista, filtros


def _montar_querystring_filtros(filtros):
    params = {k: v for k, v in filtros.items() if v}
    return urllib.parse.urlencode(params)


@app.route("/reset/")
def reset_db():
    DATABASE["turbinas"] = [dict(t) for t in DEFAULT_TURBINAS]
    return {"status": "reset ok"}


@app.route("/")
def home():
    return redirect("/ativos/turbinas-eolicas/")


@app.route("/login/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        resp = make_response(redirect("/ativos/turbinas-eolicas/"))
        if username == "usuario_sem_permissao":
            resp.set_cookie("sem_permissao", "1", path="/")
        else:
            resp.set_cookie("sem_permissao", "0", path="/")
        return resp

    return HTML_HEADER + """
    <h1>Login do Sistema</h1>
    <form method="POST">
        <div class="form-group">
            <label>Usuário:</label>
            <input type="text" name="username">
        </div>
        <div class="form-group">
            <label>Senha:</label>
            <input type="password" name="password">
        </div>
        <button type="submit" id="btn-login" class="btn btn-primary">Entrar</button>
    </form>
    """ + HTML_FOOTER


@app.route("/logout/")
def logout():
    resp = make_response(redirect("/login/"))
    resp.set_cookie("sem_permissao", "0", path="/")
    return resp


@app.route("/ativos/turbinas-eolicas/")
def listagem():
    sucesso = request.args.get("msg_sucesso", "")
    aviso = request.args.get("msg_aviso", "")
    erro = request.args.get("msg_erro", "")

    lista_filtrada, filtros = _filtrar_turbinas()
    total_registros = len(lista_filtrada)
    por_pagina = 10
    total_paginas = max(1, math.ceil(total_registros / por_pagina))

    try:
        pagina_atual = int(request.args.get("page", 1))
    except ValueError:
        pagina_atual = 1
    pagina_atual = max(1, min(pagina_atual, total_paginas))

    inicio = (pagina_atual - 1) * por_pagina
    fim = inicio + por_pagina
    lista_paginada = lista_filtrada[inicio:fim]

    qs_filtros = _montar_querystring_filtros(filtros)
    sufixo_qs = f"?{qs_filtros}" if qs_filtros else ""

    href_export_csv = f"/ativos/turbinas-eolicas/exportar/csv/{sufixo_qs}"
    href_export_pdf = f"/ativos/turbinas-eolicas/exportar/pdf/{sufixo_qs}"

    msg_html = f'<div id="mensagem-sucesso" class="alert-success">{sucesso}</div>' if sucesso else '<div id="mensagem-sucesso" style="display:none;"></div>'
    aviso_html = f'<div id="mensagem-aviso" class="alert-warning">{aviso}</div>' if aviso else '<div id="mensagem-aviso" style="display:none;"></div>'
    erro_html = f'<div id="mensagem-erro" class="alert-danger">{erro}</div>' if erro else '<div id="mensagem-erro" style="display:none;"></div>'

    linhas_html = ""
    for t in lista_paginada:
        linhas_html += f"""
        <tr data-serie="{t['numero_serie']}" data-has-historico="{'true' if t['has_historico'] else 'false'}">
            <td>{t['numero_serie']}</td>
            <td>{t['modelo']}</td>
            <td>{t['potencia_nominal']} W</td>
            <td>{t['inversor']}</td>
            <td>{t['usina']}</td>
            <td class="col-status">{t['status']}</td>
            <td>
                <a href="/ativos/turbinas-eolicas/{t['numero_serie']}/" class="btn btn-primary btn-detalhes" title="Visualizar Detalhes">Detalhes</a>
                <a href="/ativos/turbinas-eolicas/{t['numero_serie']}/editar/" class="btn btn-warning btn-editar" title="Editar">Editar</a>
                <button type="button" class="btn btn-secondary btn-alterar-status" onclick="abrirModalStatus('{t['numero_serie']}', '{t['status']}')">Status</button>
                <button type="button" class="btn btn-danger btn-excluir" title="Excluir" onclick="abrirModalExclusao('{t['numero_serie']}', {'true' if t['has_historico'] else 'false'})">Excluir</button>
            </td>
        </tr>
        """

    paginas_html = ""
    base_pag_prefix = f"?{qs_filtros}&" if qs_filtros else "?"
    pag_anterior = max(1, pagina_atual - 1)
    pag_proxima = min(total_paginas, pagina_atual + 1)
    paginas_html += f'<li><a href="{base_pag_prefix}page={pag_anterior}">&laquo; Anterior</a></li>'
    for p in range(1, total_paginas + 1):
        estilo = 'style="background:#007bff; color:white;"' if p == pagina_atual else ""
        paginas_html += f'<li><a href="{base_pag_prefix}page={p}" {estilo}>{p}</a></li>'
    paginas_html += f'<li><a href="{base_pag_prefix}page={pag_proxima}">Próximo &raquo;</a></li>'

    st_all = "selected" if filtros["status"] == "" else ""
    st_ativo = "selected" if filtros["status"] == "Ativo" else ""
    st_inativo = "selected" if filtros["status"] == "Inativo" else ""
    st_manut = "selected" if filtros["status"] == "Em Manutenção" else ""

    us_all = "selected" if filtros["usina"] == "" else ""
    us_serra = "selected" if filtros["usina"] == "Usina Serra do Mel" else ""

    fab_all = "selected" if filtros["fabricante"] == "" else ""
    fab_vestas = "selected" if filtros["fabricante"] == "Vestas Wind Systems" else ""
    fab_ge = "selected" if filtros["fabricante"] == "GE Renewable Energy" else ""

    corpo = f"""
    <h1>Listagem de Turbinas Eólicas</h1>
    {msg_html}
    {aviso_html}
    {erro_html}

    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 15px; gap: 15px;">
        <form method="GET" action="/ativos/turbinas-eolicas/" style="flex: 1;">
            <div class="filtros-grid">
                <div>
                    <label>Busca (Série ou Modelo):</label>
                    <input type="text" id="id_busca" name="busca" value="{filtros['busca']}" placeholder="Número de Série ou Modelo...">
                </div>
                <div>
                    <label>Status:</label>
                    <select name="status">
                        <option value="" {st_all}>Todos</option>
                        <option value="Ativo" {st_ativo}>Ativo</option>
                        <option value="Inativo" {st_inativo}>Inativo</option>
                        <option value="Em Manutenção" {st_manut}>Em Manutenção</option>
                    </select>
                </div>
                <div>
                    <label>Usina:</label>
                    <select name="usina">
                        <option value="" {us_all}>Todas</option>
                        <option value="Usina Serra do Mel" {us_serra}>Usina Serra do Mel</option>
                    </select>
                </div>
                <div>
                    <label>Fabricante:</label>
                    <select name="fabricante">
                        <option value="" {fab_all}>Todos</option>
                        <option value="Vestas Wind Systems" {fab_vestas}>Vestas Wind Systems</option>
                        <option value="GE Renewable Energy" {fab_ge}>GE Renewable Energy</option>
                    </select>
                </div>
                <div>
                    <label>Instalação (Início):</label>
                    <input type="date" name="data_instalacao_inicio" value="{filtros['data_instalacao_inicio']}">
                </div>
                <div>
                    <label>Instalação (Fim):</label>
                    <input type="date" name="data_instalacao_fim" value="{filtros['data_instalacao_fim']}">
                </div>
                <div>
                    <label>Potência Mínima (W):</label>
                    <input type="number" name="potencia_min" value="{filtros['potencia_min']}" placeholder="Ex: 2000000">
                </div>
            </div>
            <div style="display: flex; gap: 8px; margin-top: 8px;">
                <button type="submit" id="btn-pesquisar" class="btn btn-primary">Pesquisar</button>
                <a href="/ativos/turbinas-eolicas/" class="btn btn-secondary">Limpar Filtros</a>
            </div>
        </form>

        <div style="display: flex; flex-direction: column; gap: 8px; min-width: 210px;">
            <a href="/ativos/turbinas-eolicas/nova/" id="btn-nova-turbina" class="btn btn-success">+ Nova Turbina Eólica</a>
            <a href="{href_export_csv}" id="btn-exportar-csv" class="btn btn-info" data-single-click="true" data-loading-text="Gerando arquivo..." onclick="iniciarExportacao(this)">Exportar CSV</a>
            <a href="{href_export_pdf}" id="btn-exportar-pdf" class="btn btn-secondary" data-single-click="true" data-loading-text="Gerando arquivo..." onclick="iniciarExportacao(this)">Exportar PDF (Consolidado)</a>
        </div>
    </div>

    <p style="font-size: 0.9rem; color: #555;">Exibindo {len(lista_paginada)} de {total_registros} turbinas encontradas (Página {pagina_atual} de {total_paginas}).</p>

    <table id="tabela-turbinas">
        <thead>
            <tr>
                <th>Número de Série</th>
                <th>Modelo</th>
                <th>Potência Nominal</th>
                <th>Inversor</th>
                <th>Usina</th>
                <th>Status</th>
                <th>Ações</th>
            </tr>
        </thead>
        <tbody>
            {linhas_html if linhas_html else '<tr><td colspan="7">Nenhum registro encontrado</td></tr>'}
        </tbody>
    </table>

    <ul class="pagination">
        {paginas_html}
    </ul>

    <!-- Modal Status -->
    <div id="modal-alterar-status" class="modal">
        <div class="modal-content">
            <h3>Alterar Status Operacional</h3>
            <p>Deseja alterar o status da turbina <b id="modal-status-serie"></b> para <b>Inativo</b>?</p>
            <div style="text-align: right; margin-top: 20px;">
                <button id="btn-cancelar-status" class="btn btn-secondary" onclick="fecharModalStatus()">Cancelar</button>
                <button id="btn-confirmar-status" class="btn btn-primary" onclick="confirmarStatus()">Confirmar</button>
            </div>
        </div>
    </div>

    <!-- Modal Exclusão -->
    <div id="modal-confirmacao-exclusao" class="modal">
        <div class="modal-content">
            <h3>Confirmar Exclusão</h3>
            <p>Deseja confirmar a exclusão da turbina <b id="modal-excluir-serie"></b> do sistema?</p>
            <div style="text-align: right; margin-top: 20px;">
                <button id="btn-cancelar-exclusao" class="btn btn-secondary" onclick="fecharModalExclusao()">Cancelar</button>
                <button id="btn-confirmar-exclusao" class="btn btn-danger" onclick="confirmarExclusao()">Confirmar Exclusão</button>
            </div>
        </div>
    </div>

    <script>
        var currentSerie = '';
        var currentHasHistorico = false;

        function iniciarExportacao(btn) {{
            if (btn.getAttribute('data-processing') === 'true') {{
                return false;
            }}
            var textoOriginal = btn.innerText;
            btn.setAttribute('data-processing', 'true');
            btn.setAttribute('disabled', 'disabled');
            btn.classList.add('disabled');
            btn.innerText = 'Gerando arquivo...';
            setTimeout(function() {{
                btn.removeAttribute('data-processing');
                btn.removeAttribute('disabled');
                btn.classList.remove('disabled');
                btn.innerText = textoOriginal;
            }}, 3000);
            return true;
        }}

        function abrirModalStatus(serie, status) {{
            currentSerie = serie;
            document.getElementById('modal-status-serie').innerText = serie;
            document.getElementById('modal-alterar-status').style.display = 'block';
        }}
        function fecharModalStatus() {{
            document.getElementById('modal-alterar-status').style.display = 'none';
        }}
        function confirmarStatus() {{
            fetch('/ativos/turbinas-eolicas/' + currentSerie + '/status/', {{ method: 'POST' }});
            var row = document.querySelector("tr[data-serie='" + currentSerie + "']");
            if (row) {{
                row.querySelector(".col-status").innerText = "Inativo";
            }}
            fecharModalStatus();
            var msg = document.getElementById("mensagem-sucesso");
            msg.className = "alert-success";
            msg.innerText = "Status alterado com sucesso";
            msg.style.display = "block";
        }}

        function abrirModalExclusao(serie, hasHistorico) {{
            currentSerie = serie;
            currentHasHistorico = hasHistorico;
            document.getElementById('modal-excluir-serie').innerText = serie;
            document.getElementById('modal-confirmacao-exclusao').style.display = 'block';
        }}
        function fecharModalExclusao() {{
            document.getElementById('modal-confirmacao-exclusao').style.display = 'none';
        }}
        function confirmarExclusao() {{
            fecharModalExclusao();
            if (currentHasHistorico) {{
                var err = document.getElementById("mensagem-erro");
                err.className = "alert-danger";
                err.innerText = "Ativos com vínculos de serviço não podem ser excluídos definitivamente.";
                err.style.display = "block";
            }} else {{
                fetch('/ativos/turbinas-eolicas/' + currentSerie + '/excluir/', {{ method: 'POST' }});
                var row = document.querySelector("tr[data-serie='" + currentSerie + "']");
                if (row) {{
                    row.remove();
                }}
                var msg = document.getElementById("mensagem-sucesso");
                msg.className = "alert-success";
                msg.innerText = "Turbina eólica removida com sucesso";
                msg.style.display = "block";
            }}
        }}
    </script>
    """
    return HTML_HEADER + corpo + HTML_FOOTER


@app.route("/ativos/turbinas-eolicas/nova/", methods=["GET", "POST"])
def nova_turbina():
    if _is_sem_permissao():
        return """<!DOCTYPE html>
        <html><head><title>403 Forbidden</title></head>
        <body>
        <h1>403 Forbidden</h1>
        <p>Acesso negado: usuário sem permissão para realizar esta operação.</p>
        </body></html>""", 403

    erro = None
    erros_campos = {}

    if request.method == "POST":
        numero_serie = request.form.get("numero_serie", "").strip()
        potencia_nominal = request.form.get("potencia_nominal", "").strip()
        inversor = request.form.get("inversor", "").strip()
        modelo = request.form.get("modelo", "").strip()
        fornecedor = request.form.get("fornecedor", "").strip()
        fabricante = request.form.get("fabricante", "").strip()
        usina = request.form.get("usina", "").strip()
        data_compra = request.form.get("data_compra", "").strip()
        garantia_compra = request.form.get("garantia_compra", "").strip()
        data_instalacao = request.form.get("data_instalacao", "").strip()
        garantia_instalacao = request.form.get("garantia_instalacao", "").strip()
        data_operacao = request.form.get("data_operacao", "").strip()
        status = request.form.get("status", "Ativo")

        if inversor == "INV-INATIVO":
            erro = "O inversor selecionado se encontra indisponível."
            erros_campos["inversor"] = erro
        elif not numero_serie:
            erros_campos["numero_serie"] = "Campo obrigatório"
            erro = "Preencha todos os campos obrigatórios."
        elif not potencia_nominal:
            erros_campos["potencia_nominal"] = "Campo obrigatório"
            erro = "Preencha todos os campos obrigatórios."
        elif not inversor:
            erros_campos["inversor"] = "Campo obrigatório"
            erro = "Preencha todos os campos obrigatórios."
        elif not modelo:
            erros_campos["modelo"] = "Campo obrigatório"
            erro = "Preencha todos os campos obrigatórios."
        elif not fornecedor:
            erros_campos["fornecedor"] = "Campo obrigatório"
            erro = "Preencha todos os campos obrigatórios."
        elif numero_serie == "TUR-EOL-JA-CADASTRADO":
            erro = "O Número de Série informado já está cadastrado para outro ativo"
            erros_campos["numero_serie"] = erro
        else:
            try:
                pot = float(potencia_nominal)
                if pot <= 0:
                    erro = "A potência deve ser um valor numérico estritamente positivo."
                    erros_campos["potencia_nominal"] = erro
            except ValueError:
                erro = "A potência deve ser um valor numérico estritamente positivo."
                erros_campos["potencia_nominal"] = erro

        if not erro:
            if (data_compra and not garantia_compra) or (data_instalacao and not garantia_instalacao):
                erro = "Obrigatoriedade do preenchimento conjunto da data e de sua garantia com valor maior ou igual a zero."
            elif data_compra and data_instalacao and data_instalacao < data_compra:
                erro = "A sequência cronológica das datas deve respeitar: Compra <= Instalação <= Operação."
            elif data_instalacao and data_operacao and data_operacao < data_instalacao:
                erro = "A sequência cronológica das datas deve respeitar: Compra <= Instalação <= Operação."

        if not erro and not erros_campos:
            nova = {
                "numero_serie": numero_serie,
                "potencia_nominal": potencia_nominal,
                "rotor": "150 m (3 pas)",
                "torre": "120 m (Aco tubular)",
                "inversor": inversor,
                "usina": usina or "Usina Serra do Mel",
                "modelo": modelo,
                "fornecedor": fornecedor,
                "fabricante": fabricante,
                "posse": "Própria",
                "data_compra": data_compra,
                "garantia_compra": garantia_compra,
                "data_instalacao": data_instalacao,
                "garantia_instalacao": garantia_instalacao,
                "data_operacao": data_operacao,
                "status": status,
                "has_historico": False,
                "historico_operacional": [],
                "cooperados": [],
            }
            DATABASE["turbinas"] = [t for t in DATABASE["turbinas"] if t["numero_serie"] != numero_serie]
            DATABASE["turbinas"].append(nova)
            return redirect("/ativos/turbinas-eolicas/?msg_sucesso=Turbina+e%C3%B3lica+cadastrada+com+sucesso")

    erro_html = f'<div class="alert-danger invalid-feedback">{erro}</div>' if erro else ''

    serie_val = request.form.get('numero_serie', '')
    pot_val = request.form.get('potencia_nominal', '')
    fab_val = request.form.get('fabricante', 'Vestas Wind Systems')
    dcompra_val = request.form.get('data_compra', '')
    gcompra_val = request.form.get('garantia_compra', '')
    dinst_val = request.form.get('data_instalacao', '')
    ginst_val = request.form.get('garantia_instalacao', '')
    doper_val = request.form.get('data_operacao', '')

    corpo = f"""
    <h1>Cadastro de Turbina Eólica</h1>
    {erro_html}

    <form method="POST" id="form-turbina" novalidate>
        <div class="form-group">
            <label>Número de Série / Identificador *:</label>
            <input type="text" name="numero_serie" value="{serie_val}" required="true" class="{'is-invalid' if 'numero_serie' in erros_campos else ''}">
            {f'<span class="invalid-feedback">{erros_campos["numero_serie"]}</span>' if 'numero_serie' in erros_campos else ''}
        </div>

        <div class="form-group">
            <label>Potência Nominal em Watts *:</label>
            <input type="number" name="potencia_nominal" value="{pot_val}" required="true" class="{'is-invalid' if 'potencia_nominal' in erros_campos else ''}">
            {f'<span class="invalid-feedback">{erros_campos["potencia_nominal"]}</span>' if 'potencia_nominal' in erros_campos else ''}
        </div>

        <div class="form-group">
            <label>Inversor associado *:</label>
            <select name="inversor" id="select-inversor" required="true" onchange="atualizarUsina()" class="{'is-invalid' if 'inversor' in erros_campos else ''}">
                <option value="">Selecione um inversor...</option>
                <option value="INV-001" data-usina="Usina Serra do Mel" selected>INV-001</option>
                <option value="INV-INATIVO" data-status="inativo" data-usina="Usina Serra do Mel">INV-INATIVO (Inativo)</option>
            </select>
            {f'<span class="invalid-feedback">{erros_campos["inversor"]}</span>' if 'inversor' in erros_campos else ''}
        </div>

        <div class="form-group">
            <label>Usina / Parque Eólico (herdada):</label>
            <input type="text" name="usina" id="campo-usina" value="Usina Serra do Mel" readonly>
        </div>

        <div class="form-group">
            <label>Modelo *:</label>
            <select name="modelo" required="true" class="{'is-invalid' if 'modelo' in erros_campos else ''}">
                <option value="">Selecione um modelo...</option>
                <option value="Vestas V150" selected>Vestas V150</option>
                <option value="GE 158">GE 158</option>
            </select>
            {f'<span class="invalid-feedback">{erros_campos["modelo"]}</span>' if 'modelo' in erros_campos else ''}
        </div>

        <div class="form-group">
            <label>Fornecedor *:</label>
            <select name="fornecedor" required="true" class="{'is-invalid' if 'fornecedor' in erros_campos else ''}">
                <option value="">Selecione um fornecedor...</option>
                <option value="Vestas do Brasil" selected>Vestas do Brasil</option>
                <option value="GE Renewable Energy">GE Renewable Energy</option>
            </select>
            {f'<span class="invalid-feedback">{erros_campos["fornecedor"]}</span>' if 'fornecedor' in erros_campos else ''}
        </div>

        <div class="form-group">
            <label>Fabricante:</label>
            <input type="text" name="fabricante" value="{fab_val}">
        </div>

        <div class="form-group">
            <label>Status:</label>
            <select name="status">
                <option value="Ativo" selected>Ativo</option>
                <option value="Inativo">Inativo</option>
                <option value="Em Manutenção">Em Manutenção</option>
            </select>
        </div>

        <h3>Datas e Garantias</h3>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
            <div class="form-group">
                <label>Data de Compra:</label>
                <input type="date" name="data_compra" value="{dcompra_val}">
            </div>
            <div class="form-group">
                <label>Garantia de Compra (meses):</label>
                <input type="number" name="garantia_compra" value="{gcompra_val}">
            </div>
            <div class="form-group">
                <label>Data de Instalação:</label>
                <input type="date" name="data_instalacao" value="{dinst_val}">
            </div>
            <div class="form-group">
                <label>Garantia de Instalação (meses):</label>
                <input type="number" name="garantia_instalacao" value="{ginst_val}">
            </div>
            <div class="form-group">
                <label>Data de Entrada em Operação:</label>
                <input type="date" name="data_operacao" value="{doper_val}">
            </div>
        </div>

        <div style="margin-top: 20px;">
            <button type="submit" id="btn-salvar" class="btn btn-success">Salvar</button>
            <a href="/ativos/turbinas-eolicas/" class="btn btn-secondary">Cancelar</a>
        </div>
    </form>

    <script>
        function atualizarUsina() {{
            var select = document.getElementById("select-inversor");
            var usina = select.options[select.selectedIndex].getAttribute("data-usina") || "";
            document.getElementById("campo-usina").value = usina;
        }}
    </script>
    """
    return HTML_HEADER + corpo + HTML_FOOTER


# 13 colunas obrigatórias definidas no UCS002 [RN1]
COLUNAS_CSV_CAMPOS = [
    "numero_serie",
    "potencia_nominal",
    "modelo",
    "fabricante",
    "fornecedor",
    "usina",
    "inversor",
    "posse",
    "status",
    "garantia_compra",
    "garantia_instalacao",
    "data_instalacao",
    "data_operacao",
]

COLUNAS_CSV_HEADER = [
    "Número de Série",
    "Potência",
    "Modelo",
    "Fabricante",
    "Fornecedor",
    "Usina",
    "Inversor",
    "Posse",
    "Situação",
    "Garantia de Compra",
    "Garantia de Instalação",
    "Data de Instalação",
    "Data de Entrada em Operação",
]


def _gerar_pdf_binario(linhas_texto, titulo_cabecalho="BVapp - Relatorio Consolidado de Turbinas Eolicas"):
    """Gera um documento PDF 1.4 válido em memória sem dependências externas."""
    linhas_por_pagina = 35
    paginas_texto = [
        linhas_texto[i:i + linhas_por_pagina]
        for i in range(0, max(1, len(linhas_texto)), linhas_por_pagina)
    ]

    objetos = []
    # Objeto 1: Catalog
    objetos.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    # Objeto 2: Pages (preenchido depois)
    objetos.append(b"")
    # Objeto 3: Font
    objetos.append(b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>\nendobj\n")

    page_ids = []
    for idx_pag, bloco in enumerate(paginas_texto, start=1):
        page_obj_id = len(objetos) + 1
        content_obj_id = page_obj_id + 1
        page_ids.append(page_obj_id)

        comandos = [b"BT", b"/F1 8 Tf", b"40 800 Td", b"12 TL"]
        cabecalho_pag = f"{titulo_cabecalho} | Pagina {idx_pag} de {len(paginas_texto)}"
        for linha in [cabecalho_pag, "-" * 95] + bloco:
            limpa = (
                linha.encode("latin-1", errors="replace")
                .replace(b"\\", b"\\\\")
                .replace(b"(", b"\\(")
                .replace(b")", b"\\)")
            )
            comandos.append(b"(" + limpa + b") Tj T*")
        comandos.append(b"ET")
        stream_bytes = b"\n".join(comandos)

        page_dict = (
            f"{page_obj_id} 0 obj\n"
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 3 0 R >> >> /Contents {content_obj_id} 0 R >>\n"
            f"endobj\n"
        ).encode("ascii")
        content_dict = (
            f"{content_obj_id} 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        )
        objetos.append(page_dict)
        objetos.append(content_dict)

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objetos[1] = f"2 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>\nendobj\n".encode("ascii")

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objetos:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))

    pdf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(pdf)


@app.route("/ativos/turbinas-eolicas/exportar/csv/")
def exportar_csv():
    if _is_sem_permissao():
        return """<!DOCTYPE html>
        <html><head><title>403 Forbidden</title></head>
        <body>
        <h1>403 Forbidden</h1>
        <p>Acesso negado: usuário sem permissão para exportar relatórios.</p>
        </body></html>""", 403

    if request.args.get("simular_falha") == "1":
        corpo_erro = """
        <h1>Exportação de Turbinas Eólicas</h1>
        <div id="mensagem-erro" class="alert-danger">
            Falha na obtenção do arquivo devido a instabilidade temporária. Por favor, tente novamente.
        </div>
        <a href="/ativos/turbinas-eolicas/" class="btn btn-secondary">Voltar para listagem</a>
        """
        return HTML_HEADER + corpo_erro + HTML_FOOTER, 503

    lista, filtros = _filtrar_turbinas()

    if not lista:
        corpo_vazio = """
        <h1>Exportação de Turbinas Eólicas</h1>
        <div id="mensagem-aviso" class="alert-warning">
            Não existem registros para exportação com os filtros aplicados.
        </div>
        <a href="/ativos/turbinas-eolicas/" class="btn btn-secondary">Voltar para listagem</a>
        """
        return HTML_HEADER + corpo_vazio + HTML_FOOTER, 200

    output = io.StringIO()
    writer = csv.writer(output, delimiter=";")
    writer.writerow(COLUNAS_CSV_HEADER)
    for t in lista:
        writer.writerow([t.get(c, "") for c in COLUNAS_CSV_CAMPOS])

    conteudo = output.getvalue()
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome_arquivo = f"turbinas_eolicas_{now}.csv"

    resp = make_response(conteudo)
    resp.headers["Content-Type"] = "text/csv; charset=utf-8"
    resp.headers["Content-Disposition"] = f"attachment; filename={nome_arquivo}"
    return resp


@app.route("/ativos/turbinas-eolicas/exportar/pdf/")
def exportar_pdf():
    if _is_sem_permissao():
        return """<!DOCTYPE html>
        <html><head><title>403 Forbidden</title></head>
        <body>
        <h1>403 Forbidden</h1>
        <p>Acesso negado: usuário sem permissão para exportar relatórios.</p>
        </body></html>""", 403

    if request.args.get("simular_falha") == "1":
        corpo_erro = """
        <h1>Exportação de Turbinas Eólicas</h1>
        <div id="mensagem-erro" class="alert-danger">
            Falha na obtenção do arquivo devido a instabilidade temporária. Por favor, tente novamente.
        </div>
        <a href="/ativos/turbinas-eolicas/" class="btn btn-secondary">Voltar para listagem</a>
        """
        return HTML_HEADER + corpo_erro + HTML_FOOTER, 503

    lista, filtros = _filtrar_turbinas()
    now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    if not lista:
        corpo_vazio = """
        <h1>Exportação de Turbinas Eólicas</h1>
        <div id="mensagem-aviso" class="alert-warning">
            Não existem registros para exportação com os filtros aplicados.
        </div>
        <a href="/ativos/turbinas-eolicas/" class="btn btn-secondary">Voltar para listagem</a>
        """
        return HTML_HEADER + corpo_vazio + HTML_FOOTER, 200

    resumo_filtros = ", ".join(f"{k}={v}" for k, v in filtros.items() if v) or "Nenhum"
    linhas = [
        f"Emitido em: {now} | Total de registros: {len(lista)}",
        f"Filtros aplicados: {resumo_filtros}",
        "",
        "Serie | Potencia(W) | Modelo | Fabricante | Usina | Situacao",
    ]
    for t in lista:
        linhas.append(
            f"{t['numero_serie']} | {t['potencia_nominal']} | {t['modelo']} | {t['fabricante']} | {t['usina']} | {t['status']}"
        )

    pdf_bytes = _gerar_pdf_binario(linhas)
    nome_arquivo = f"relatorio_turbinas_eolicas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

    resp = make_response(pdf_bytes)
    resp.headers["Content-Type"] = "application/pdf"
    resp.headers["Content-Disposition"] = f"attachment; filename={nome_arquivo}"
    return resp


@app.route("/ativos/turbinas-eolicas/<serie>/exportar/pdf/")
def exportar_ficha_individual_pdf(serie):
    if _is_sem_permissao():
        return """<!DOCTYPE html>
        <html><head><title>403 Forbidden</title></head>
        <body>
        <h1>403 Forbidden</h1>
        <p>Acesso negado: usuário sem permissão para exportar fichas individuais.</p>
        </body></html>""", 403

    turbina = next((t for t in DATABASE["turbinas"] if t["numero_serie"] == serie), None)
    if not turbina:
        corpo_erro = """
        <h1>Ficha Técnica Individual</h1>
        <div id="mensagem-erro" class="alert-danger">
            O ativo solicitado não foi encontrado ou está indisponível para exportação.
        </div>
        <a href="/ativos/turbinas-eolicas/" class="btn btn-secondary">Voltar para listagem</a>
        """
        return HTML_HEADER + corpo_erro + HTML_FOOTER, 404

    now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    linhas = [
        f"FICHA TECNICA INDIVIDUAL - ATIVO: {turbina['numero_serie']}",
        f"Emitido em: {now}",
        "",
        "1. IDENTIFICACAO E VINCULOS PATRIMONIAIS",
        f"Numero de Serie: {turbina['numero_serie']}",
        f"Usina / Parque Eolico: {turbina['usina']}",
        f"Inversor Associado: {turbina['inversor']}",
        f"Posse: {turbina.get('posse', 'Propria')}",
        f"Situacao Operacional: {turbina['status']}",
        "",
        "2. PARAMETROS TECNICOS DE ENGENHARIA",
        f"Modelo: {turbina['modelo']}",
        f"Potencia Nominal: {turbina['potencia_nominal']} W",
        f"Rotor: {turbina.get('rotor', '150 m (3 pas)')}",
        f"Torre: {turbina.get('torre', '120 m (Aco tubular)')}",
        f"Fabricante: {turbina['fabricante']}",
        f"Fornecedor: {turbina['fornecedor']}",
        "",
        "3. DATAS CONTRATUAIS E GARANTIAS",
        f"Data de Compra: {turbina['data_compra']} | Garantia de Compra: {turbina['garantia_compra']} meses",
        f"Data de Instalacao: {turbina['data_instalacao']} | Garantia de Instalacao: {turbina['garantia_instalacao']} meses",
        f"Data de Entrada em Operacao: {turbina['data_operacao']}",
    ]

    if turbina.get("has_historico") or turbina.get("historico_operacional"):
        linhas.append("")
        linhas.append("4. SECAO COMPLEMENTAR - HISTORICO OPERACIONAL E MANUTENCAO")
        itens_hist = turbina.get("historico_operacional") or [
            "OS-2025-001 | Manutencao Preventiva Registrada | Concluida"
        ]
        for item in itens_hist:
            linhas.append(f"- {item}")

        linhas.append("")
        linhas.append("5. SECAO COMPLEMENTAR - COOPERATIVA E PARTICIPACAO")
        itens_coop = turbina.get("cooperados") or [
            "Cooperativa Eolica Regional (Vinculo Ativo)"
        ]
        for coop in itens_coop:
            linhas.append(f"- {coop}")

    pdf_bytes = _gerar_pdf_binario(
        linhas,
        titulo_cabecalho=f"BVapp - Ficha Tecnica Individual ({turbina['numero_serie']})"
    )
    nome_arquivo = f"ficha_tecnica_{turbina['numero_serie']}.pdf"

    resp = make_response(pdf_bytes)
    resp.headers["Content-Type"] = "application/pdf"
    resp.headers["Content-Disposition"] = f"attachment; filename={nome_arquivo}"
    return resp


@app.route("/ativos/turbinas-eolicas/<serie>/")
def detalhes(serie):
    turbina = next((t for t in DATABASE["turbinas"] if t["numero_serie"] == serie), None)
    if not turbina:
        return "Turbina não encontrada", 404

    secoes_extra_html = ""
    if turbina.get("has_historico"):
        hist_li = "".join(f"<li>{item}</li>" for item in turbina.get("historico_operacional", []))
        coop_li = "".join(f"<li>{item}</li>" for item in turbina.get("cooperados", []))
        secoes_extra_html = f"""
        <hr>
        <h3>Histórico Operacional e Manutenção</h3>
        <ul>{hist_li}</ul>
        <h3>Cooperativa e Participação</h3>
        <ul>{coop_li}</ul>
        """

    corpo = f"""
    <h1>Detalhes da Turbina Eólica</h1>
    <div id="detalhes-turbina" style="background: #f8f9fa; padding: 20px; border-radius: 6px;">
        <p><b>Número de Série:</b> {turbina['numero_serie']}</p>
        <p><b>Potência Nominal:</b> {turbina['potencia_nominal']} W</p>
        <p><b>Rotor:</b> {turbina.get('rotor', '150 m (3 pas)')}</p>
        <p><b>Torre:</b> {turbina.get('torre', '120 m (Aco tubular)')}</p>
        <p><b>Inversor:</b> {turbina['inversor']}</p>
        <p><b>Usina:</b> {turbina['usina']}</p>
        <p><b>Modelo:</b> {turbina['modelo']}</p>
        <p><b>Fornecedor:</b> {turbina['fornecedor']}</p>
        <p><b>Fabricante:</b> {turbina['fabricante']}</p>
        <p><b>Posse:</b> {turbina.get('posse', 'Própria')}</p>
        <p><b>Status:</b> {turbina['status']}</p>
        <p><b>Data de Compra:</b> {turbina['data_compra']} (Garantia: {turbina['garantia_compra']} meses)</p>
        <p><b>Data de Instalação:</b> {turbina['data_instalacao']} (Garantia: {turbina['garantia_instalacao']} meses)</p>
        <p><b>Data de Operação:</b> {turbina['data_operacao']}</p>
        {secoes_extra_html}
    </div>
    <div style="margin-top: 15px; display: flex; gap: 10px;">
        <a href="/ativos/turbinas-eolicas/{turbina['numero_serie']}/exportar/pdf/" id="btn-exportar-ficha-pdf" class="btn btn-primary">Exportar Ficha Técnica (PDF)</a>
        <a href="/ativos/turbinas-eolicas/" class="btn btn-secondary">Voltar para listagem</a>
    </div>
    """
    return HTML_HEADER + corpo + HTML_FOOTER


@app.route("/ativos/turbinas-eolicas/<serie>/editar/", methods=["GET", "POST"])
def editar(serie):
    turbina = next((t for t in DATABASE["turbinas"] if t["numero_serie"] == serie), None)
    if not turbina:
        return "Turbina não encontrada", 404

    if request.method == "POST":
        turbina["potencia_nominal"] = request.form.get("potencia_nominal", turbina["potencia_nominal"])
        turbina["status"] = request.form.get("status", turbina["status"])
        return redirect("/ativos/turbinas-eolicas/?msg_sucesso=Dados+da+turbina+e%C3%B3lica+atualizados+com+sucesso")

    status_ativo = 'selected' if turbina['status'] == 'Ativo' else ''
    status_inativo = 'selected' if turbina['status'] == 'Inativo' else ''
    status_manut = 'selected' if turbina['status'] == 'Em Manutenção' else ''

    corpo = f"""
    <h1>Editar Turbina Eólica</h1>
    <form method="POST">
        <div class="form-group">
            <label>Número de Série:</label>
            <input type="text" name="numero_serie" value="{turbina['numero_serie']}" readonly>
        </div>
        <div class="form-group">
            <label>Potência Nominal em Watts:</label>
            <input type="number" name="potencia_nominal" value="{turbina['potencia_nominal']}">
        </div>
        <div class="form-group">
            <label>Status:</label>
            <select name="status">
                <option value="Ativo" {status_ativo}>Ativo</option>
                <option value="Inativo" {status_inativo}>Inativo</option>
                <option value="Em Manutenção" {status_manut}>Em Manutenção</option>
            </select>
        </div>
        <button type="submit" id="btn-salvar" class="btn btn-success">Salvar</button>
        <a href="/ativos/turbinas-eolicas/" class="btn btn-secondary">Cancelar</a>
    </form>
    """
    return HTML_HEADER + corpo + HTML_FOOTER


@app.route("/ativos/turbinas-eolicas/<serie>/excluir/", methods=["POST"])
def excluir_ativo(serie):
    DATABASE["turbinas"] = [t for t in DATABASE["turbinas"] if t["numero_serie"] != serie]
    return {"status": "ok"}


@app.route("/ativos/turbinas-eolicas/<serie>/status/", methods=["POST"])
def alterar_status_ativo(serie):
    turbina = next((t for t in DATABASE["turbinas"] if t["numero_serie"] == serie), None)
    if turbina:
        turbina["status"] = "Inativo"
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
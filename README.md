# BVAPP — Cenários de Teste de Ícaro

Projeto da atividade **Elaboração e Automação de Cenários de Teste (TDD) do BVapp**, da disciplina **Verificação, Validação e Teste de Software (VVTS)**.

**Responsável acadêmico:** Ícaro Pontes.  
**Data:** 30/11/2026.  
**Módulo:** Gestão de Ativos — Turbinas Eólicas (EPIC 2.1.2).  

## 🎯 Arquitetura da Entrega

Em conformidade com a estrutura de testes funcionais (TDD) e o feedback da disciplina:
1. **1 Cenário de CRUD Completo (`UCS001 — Manter turbinas eólicas` — 12 testes):**
   - **Fluxo Principal (`[FP]`):** Inclusão, consulta, atualização e exclusão integradas em um ciclo completo (`test_crud_completo_turbina_eolica`).
   - **Fluxos Alternativos (`[A4]` a `[A14]`):** Métodos independentes cobrindo validações de campos obrigatórios, duplicidade de número de série, potência inválida, cronologia de datas, par de garantias, inversor inativo, alteração rápida de status com confirmação/cancelamento, impedimentos de exclusão por histórico e controle de autorização (`403 Forbidden`).
2. **Cenários Isolados para Funcionalidades Não-CRUD:**
   - **`UCS002 — Exportar consulta de turbinas eólicas` (6 testes):** Extração em lote da consulta filtrada nos formatos CSV (13 colunas obrigatórias) e PDF consolidado, além de filtros combinados (`AND`), bloqueio de consulta vazia, autorização e controle de duplo clique/falha.
   - **`UCS003 — Exportar ficha técnica individual de turbina eólica` (4 testes):** Emissão diagramada em PDF da ficha técnica individual, inclusão de seções complementares (histórico operacional e cooperativa), tratamento de ativo inexistente e controle de acesso.
3. **Aplicação Alvo de Validação (`app/server.py`):**
   - Servidor web em Flask que implementa as rotas, regras de negócio, paginação, filtros e geradores de CSV/PDF utilizados para validar toda a suíte Selenium em ciclo TDD.

---

## 📋 Lista de Cenários de Teste

| Identificador | Título do Cenário | Arquivo | Natureza | Cobertura / Status TDD |
| :--- | :--- | :--- | :--- | :--- |
| **UCS001** | [Manter turbinas eólicas](functional_tests/ativos/turbinas_eolicas/UCS001_manter_turbinas_eolicas.py) | `UCS001_manter_turbinas_eolicas.py` | CRUD Completo | **12 testes (`OK`):** FP (CRUD integrado) + 11 fluxos alternativos (`[A4]` a `[A14]`). |
| **UCS002** | [Exportar consulta de turbinas eólicas](functional_tests/ativos/turbinas_eolicas/UCS002_exportar_consulta_turbinas_eolicas.py) | `UCS002_exportar_consulta_turbinas_eolicas.py` | Funcionalidade Não-CRUD | **6 testes (`OK`):** FP (CSV 13 colunas) + 5 fluxos alternativos (`[A1]` a `[A5]`). |
| **UCS003** | [Exportar ficha técnica individual de turbina eólica](functional_tests/ativos/turbinas_eolicas/UCS003_exportar_ficha_individual_turbina.py) | `UCS003_exportar_ficha_individual_turbina.py` | Funcionalidade Não-CRUD | **4 testes (`OK`):** FP (PDF individual) + 3 fluxos alternativos (`[A1]` a `[A3]`). |

---

## 🚀 Como Executar os Testes Automatizados

### Pré-requisitos
- Python 3.12+ e navegador Google Chrome instalados.
- Dependências Python (`flask` e `selenium`):
  pip install flask selenium

### Passo a Passo de Execução
1. **Iniciar a aplicação alvo (Terminal 1):**
   python app/server.py

2. **Executar toda a suíte de testes funcionais (Terminal 2):**
   python -m unittest discover -s functional_tests/ativos/turbinas_eolicas -p "UCS*.py" -v

3. **Executar um cenário específico individualmente:**
   python functional_tests/ativos/turbinas_eolicas/UCS001_manter_turbinas_eolicas.py
   python functional_tests/ativos/turbinas_eolicas/UCS002_exportar_consulta_turbinas_eolicas.py
   python functional_tests/ativos/turbinas_eolicas/UCS003_exportar_ficha_individual_turbina.py

---

## 🧭 Documentação de Apoio

1. [Escopo e Fontes](docs/escopo-e-fontes.md) — Contextualização dos requisitos da Epic 2.1.2.
2. [Matriz de Rastreabilidade](docs/matriz-rastreabilidade.md) — Mapeamento entre requisitos, fluxos TDD e métodos de teste automatizados.
3. [Pendências](docs/pendencias.md) — Catálogo de lacunas e definições dos requisitos.
4. [Roteiro de Apresentação](docs/roteiro-apresentacao.md) — Guia estruturado de demonstração do projeto.
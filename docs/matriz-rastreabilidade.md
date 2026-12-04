# Matriz de Rastreabilidade

Mapeamento dos cenários da Epic 2.1.2 e dos testes automatizados da aplicação Django + JSON. A suíte funcional Selenium contém 22 testes; a suíte unitária e de rotas contém 18.

| Cenário | Arquivo | Requisitos relacionados | Cobertura | Testes |
|---|---|---|---|---:|
| **UCS001 — Manter turbinas eólicas** | [test_UCS001_manter_turbinas_eolicas.py](../functional_tests/ativos/turbinas_eolicas/test_UCS001_manter_turbinas_eolicas.py) | FEATURE-2.1.2.1 (CA-01 a 19); FEATURE-2.1.2.2 (CA-01 a 13, US #28740); FEATURE-2.1.2.3 (CA-01 a 14, US #29056); FEATURE-2.1.2.4 (CA-01 a 06) | Inclusão integrada a consulta, detalhes, edição e exclusão; campos obrigatórios; unicidade dinâmica da série; potência; cronologia e garantias; inversor inativo; status com confirmar/cancelar; exclusão com histórico bloqueada; autorização 403. | 12 funcionais |
| **UCS002 — Exportar consulta de turbinas eólicas** | [test_UCS002_exportar_consulta_turbinas_eolicas.py](../functional_tests/ativos/turbinas_eolicas/test_UCS002_exportar_consulta_turbinas_eolicas.py) | FEATURE de Exportação; FEATURE-2.1.2.2 (CA-2.1.2.2.04, CA-2.1.2.2.07) | CSV com 13 colunas e todos os resultados; PDF coletivo; filtros combinados (AND); consulta vazia; autorização 403; tratamento de falha e bloqueio contra duplo clique. | 6 funcionais |
| **UCS003 — Exportar ficha técnica individual** | [test_UCS003_exportar_ficha_individual_turbina.py](../functional_tests/ativos/turbinas_eolicas/test_UCS003_exportar_ficha_individual_turbina.py) | FEATURE de Exportação; FEATURE-2.1.2.2 (US #28740) | PDF individual; dados exclusivos do ativo; histórico operacional e cooperativa; ativo inexistente; autorização 403. | 4 funcionais |
| **Testes unitários e de rotas** | [Pacote turbinas/tests/](../turbinas/tests/) | Persistência, regras do domínio e critérios dos três cenários | Um caso por arquivo; leitura/gravação JSON, catálogo inicial, CRUD do repositório, unicidade, validações, edição, proteção por histórico, filtros AND, CSV, PDF e permissões. | 18 unitários |

## Evidência TDD da fase 3

Os ciclos foram registrados no histórico Git com commits distintos para testes Red, implementação Green e refatoração:

- **Persistência JSON:** `80db770` (Red), `9c7f415` (Green), `e8aa2b4` (Refactor).
- **Regras de negócio:** `2c0b360` (Red), `33e5625` (Green), `583f5f5` (Refactor).
- **Rotas e relatórios:** `3a3d5ba` (Red), `d9fb7bd` (Green), `0494dd0` (Refactor).
- **Validação da cronologia parcial:** `5b617cb` (Red), `bb98ac8` (Green).

Execução final: `./run_tests.sh` no Linux ou `./run_tests.ps1` no Windows executa 40 testes (18 unitários e 22 funcionais). Ambos os modos, headless e navegador visível (`-Headed` no PowerShell), foram aprovados.

# Escopo e Fontes

## 1. Diretrizes da atividade

- Requisitos que envolvem CRUD são organizados em um cenário de manutenção com o fluxo principal de inclusão e fluxos alternativos para consulta, edição e exclusão.
- Funcionalidades que não são CRUD permanecem em cenários próprios.
- Os cenários são automatizados com Selenium e `unittest`, seguindo a estrutura didática das Aulas 06 e 06B.
- A aplicação de demonstração foi migrada para Django. Os dados do domínio são persistidos em arquivo JSON, sem banco SQL para turbinas.

## 2. Cenários desenvolvidos

1. **UCS001 — Manter turbinas eólicas (12 testes funcionais):** ciclo CRUD e fluxos de validação, unicidade dinâmica de número de série, potência, datas, garantias, inversor inativo, alteração de status, proteção contra exclusão com histórico e autorização.
2. **UCS002 — Exportar consulta (6 testes funcionais):** exportação em CSV com 13 colunas, PDF coletivo, filtros combinados, consulta vazia, permissões e tratamento de falhas.
3. **UCS003 — Exportar ficha individual (4 testes funcionais):** PDF individual, dados técnicos e vínculos, seções de histórico/cooperativa, identificador ausente e permissões.
4. **Testes unitários e de rotas (18 testes):** repositório JSON, regras de domínio, filtros, rotas e relatórios.

## 3. Organização da aplicação

- `config/`: configuração do projeto Django.
- `turbinas/repository.py`: persistência JSON e catálogo de demonstração.
- `turbinas/services.py` e `turbinas/validators.py`: operações e regras de domínio.
- `turbinas/views.py` e `turbinas/urls.py`: páginas e rotas HTTP.
- `turbinas/reports.py`: geração de CSV e PDF.
- `turbinas/templates/turbinas/`: templates HTML.
- `functional_tests/`: testes de ponta a ponta com Selenium.

O arquivo padrão de dados é `data/turbinas.json`; `TURBINAS_DATA_FILE` permite selecionar outro caminho, inclusive temporário para testes. O SQLite em memória do settings é usado apenas pelo runner do Django, sem armazenar registros de turbinas.

## 4. Fontes de requisitos

- **FEATURE-2.1.2.1:** Inclusão de turbinas eólicas (CA-2.1.2.1.01 a .19).
- **FEATURE-2.1.2.2:** Consulta de turbinas eólicas (CA-2.1.2.2.01 a .13 e US #28740).
- **FEATURE-2.1.2.3:** Atualização de turbinas eólicas (CA-2.1.2.3.01 a .14 e US #29056).
- **FEATURE-2.1.2.4:** Exclusão de turbinas eólicas (CA-2.1.2.4.01 a .06).
- **FEATURE de Exportação:** formatos, filtros, ficha individual e entrega dos arquivos.

## 5. Referências didáticas

- [Aula 06 — Introdução ao TDD (Prof. Maxwell Amaral)](https://maxwellamaral.github.io/aula-eng-testes/docs/06-introducao-tdd/).
- [Exemplo UCS001 — Manter produtos](https://raw.githubusercontent.com/maxwellamaral/maxwellamaral.github.io/refs/heads/main/specs/tests/products/UCS001-manter-produtos.py).
- [Aula 06B — Automação funcional e Selenium](https://maxwellamaral.github.io/aula-eng-testes/docs/06b-testes-funcionais/).

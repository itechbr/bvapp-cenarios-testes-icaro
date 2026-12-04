# BVAPP — Turbinas Eólicas

Projeto acadêmico da disciplina **Verificação, Validação e Teste de Software (VVTS)**, de Ícaro Pontes. O módulo demonstra cenários automatizados para Gestão de Ativos — Turbinas Eólicas (EPIC 2.1.2).

## Arquitetura

- **Django** atende as páginas, operações CRUD e exportações.
- **JSON** persiste os registros em `data/turbinas.json`. O caminho pode ser alterado com `TURBINAS_DATA_FILE`.
- `turbinas/repository.py` contém a leitura e gravação; `services.py` e `validators.py` concentram as regras do domínio; `reports.py` gera CSV e PDF; os templates HTML ficam em `turbinas/templates/turbinas/`.
- A aplicação não usa banco SQL para os dados de turbinas. O SQLite em memória configurado no Django serve apenas ao harness de testes.
- `functional_tests/` contém os cenários Selenium. `turbinas/tests/` contém os testes unitários e de rotas, com nomes em português e um caso por arquivo; `apoio.py` mantém as fixtures compartilhadas.

## Cenários automatizados

| Identificador | Cenário | Arquivo | Testes |
|---|---|---|---:|
| UCS001 | Manter turbinas eólicas: CRUD completo e fluxos alternativos | [test_UCS001_manter_turbinas_eolicas.py](functional_tests/ativos/turbinas_eolicas/test_UCS001_manter_turbinas_eolicas.py) | 12 |
| UCS002 | Exportar consulta coletiva em CSV/PDF | [test_UCS002_exportar_consulta_turbinas_eolicas.py](functional_tests/ativos/turbinas_eolicas/test_UCS002_exportar_consulta_turbinas_eolicas.py) | 6 |
| UCS003 | Exportar ficha técnica individual em PDF | [test_UCS003_exportar_ficha_individual_turbina.py](functional_tests/ativos/turbinas_eolicas/test_UCS003_exportar_ficha_individual_turbina.py) | 4 |

O projeto também tem 18 testes unitários para persistência, regras de negócio, rotas, filtros e exportações.

## Instalação

Requisitos: Python 3.11 ou superior e Google Chrome (ou Firefox, se selecionado no runner).

Com [uv](https://docs.astral.sh/uv/):

```powershell
uv sync
```

Ou com pip:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Executar a aplicação

```powershell
uv run python manage.py runserver
```

Sem `uv`, use `python manage.py runserver`. A aplicação fica em `http://127.0.0.1:8000/`. Na primeira leitura, o arquivo JSON é criado com o catálogo de demonstração.

Para usar outro arquivo de dados, defina `TURBINAS_DATA_FILE` antes de iniciar o servidor. Em PowerShell:

```powershell
$env:TURBINAS_DATA_FILE = "D:\dados\turbinas.json"
uv run python manage.py runserver
```

## Executar os testes

O comando recomendado executa os testes unitários e Selenium em modo headless e funciona no Windows e Linux:

```powershell
.\run_tests.ps1
```

```bash
./run_tests.sh
```

Para executar os testes com a janela do navegador visível:

```powershell
.\run_tests.ps1 -Headed
```

```bash
HEADLESS=0 ./run_tests.sh
```

Para rodar apenas os testes unitários:

```powershell
uv run python manage.py test turbinas -v 2
```

O runner usa `uv` quando disponível e `python`/`python3` como alternativa. `SELENIUM_BROWSER=firefox` seleciona Firefox; por padrão, usa Chrome.

## Histórico TDD

Os ciclos da fase 3 estão registrados em commits separados: testes Red, implementação Green e refatoração. O histórico inclui os ciclos de persistência JSON, regras do domínio e rotas/relatórios.

## Documentação

- [Escopo e fontes](docs/escopo-e-fontes.md)
- [Matriz de rastreabilidade](docs/matriz-rastreabilidade.md)
- [Pendências de requisitos](docs/pendencias.md)
- [Roteiro de apresentação](docs/roteiro-apresentacao.md)

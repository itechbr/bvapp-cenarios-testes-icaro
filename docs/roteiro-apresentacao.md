# Roteiro de Apresentação dos Testes — 5 Minutos

**Aluno:** Ícaro Pontes  
**Disciplina:** Verificação, Validação e Teste de Software (VVTS)  
**Módulo:** Gestão de Ativos — Turbinas Eólicas (EPIC 2.1.2)

## Antes de começar

- Abra o repositório no VS Code e deixe o terminal integrado na pasta do projeto.
- Confirme que as dependências estão instaladas (`uv sync`) e que o Chrome está disponível para Selenium.
- Deixe abertas a pasta `turbinas/tests/`, a pasta `functional_tests/ativos/turbinas_eolicas/` e `docs/matriz-rastreabilidade.md`.
- Para uma demonstração curta, rode um teste unitário e um teste funcional isolados. A suíte completa leva mais tempo; mostre seu resultado já concluído ou inicie-a no começo da apresentação.

## 0:00–0:40 — Objetivo e arquitetura

**Fale:**

> “Este projeto verifica os fluxos de gestão de turbinas eólicas do BVapp. A aplicação usa Django, e os dados das turbinas ficam persistidos em JSON, sem banco SQL para o domínio. A validação combina testes unitários e testes funcionais com Selenium.”

**Mostre:** `turbinas/repository.py`, `turbinas/views.py` e `turbinas/reports.py`.

## 0:40–1:35 — Testes unitários, um caso por arquivo

**Fale:**

> “Os 18 testes unitários estão separados: cada arquivo contém um caso e tem nome em português. As fixtures compartilhadas ficam em `apoio.py`. Essa organização permite localizar e executar um comportamento específico sem misturar vários casos no mesmo arquivo.”

**Mostre:** alguns arquivos de `turbinas/tests/`, como `test_repositorio_cria_busca.py` e `test_unicidade_dinamica_numero_serie.py`, depois execute todos os unitários:

```powershell
uv run python manage.py test turbinas -v 2
```

**Aponte no resultado:** `Found 18 test(s)` e `OK`.

Para executar somente um arquivo/caso:

```powershell
uv run python manage.py test turbinas.tests.test_unicidade_dinamica_numero_serie -v 2
```

## 1:35–3:10 — Testes funcionais UCS001

**Fale:**

> “O UCS001 mantém o CRUD em um cenário integrado: inclui uma turbina e depois consulta, visualiza, edita e exclui esse registro. Os outros testes cobrem regras alternativas, como série duplicada, potência inválida, datas e garantias, inversor inativo, status e bloqueio de exclusão com histórico.”

**Mostre:** `test_UCS001_manter_turbinas_eolicas.py`. Destaque que o caso de duplicidade cadastra uma série durante o próprio teste e tenta cadastrá-la novamente; isso comprova a regra dinâmica.

Para demonstrar esse caso isoladamente:

```powershell
uv run python manage.py test functional_tests.ativos.turbinas_eolicas.test_UCS001_manter_turbinas_eolicas.ManterTurbinasEolicasTest.test_a5_tentativa_inclusao_numero_serie_duplicado -v 2
```

## 3:10–4:00 — Exportações UCS002 e UCS003

**Fale:**

> “O UCS002 verifica a exportação coletiva: CSV com 13 colunas, PDF, filtros combinados, consulta vazia e controle de acesso. O UCS003 verifica a ficha técnica individual em PDF e garante que ela não misture dados de outras turbinas.”

**Mostre:** os arquivos `test_UCS002_exportar_consulta_turbinas_eolicas.py` e `test_UCS003_exportar_ficha_individual_turbina.py`.

## 4:00–5:00 — Execução completa, TDD e encerramento

**Fale:**

> “No total são 40 testes: 18 unitários e 22 funcionais. Os ciclos de persistência, regras e rotas foram registrados em commits Red, Green e Refactor. A matriz relaciona os critérios aos testes. As dúvidas que dependem de confirmação dos requisitos estão em `docs/pendencias.md`.”

**Mostre:** `docs/matriz-rastreabilidade.md` e os commits no histórico Git. Para executar tudo em modo headless:

```powershell
.\run_tests.ps1
```

Para executar tudo com a janela do navegador visível:

```powershell
.\run_tests.ps1 -Headed
```

**Feche com:**

> “A suíte completa está organizada para ser reproduzida pelo runner do projeto. Obrigado.”

# Roteiro de Apresentação — 5 Minutos

**Aluno:** Ícaro Pontes  
**Disciplina:** Verificação, Validação e Teste de Software (VVTS)  
**Módulo:** Gestão de Ativos — Turbinas Eólicas (EPIC 2.1.2)

---

### [0:00–0:50] Objetivo e arquitetura

- Apresente o projeto de cenários e automação de testes para o módulo de Turbinas Eólicas do BVapp.
- Explique a organização: Django atende páginas e operações; o repositório mantém dados em JSON; os relatórios são gerados em CSV e PDF.
- O projeto não usa banco SQL para os registros de turbinas.

### [0:50–2:40] UCS001 — Manter turbinas eólicas

- Abra `functional_tests/ativos/turbinas_eolicas/test_UCS001_manter_turbinas_eolicas.py`.
- Mostre o fluxo CRUD completo e os fluxos alternativos: obrigatoriedade, número de série duplicado, potência, datas e garantias, inversor indisponível, status com confirmação/cancelamento, exclusão bloqueada por histórico e autorização.
- Destaque que a duplicidade é testada com uma série criada durante o próprio caso, validando a consulta aos dados persistidos.

### [2:40–4:00] UCS002 e UCS003 — Exportações

- UCS002 cobre CSV com 13 colunas, exportação coletiva, filtros combinados, consulta vazia, acesso negado e falha de exportação.
- UCS003 cobre a ficha individual em PDF, seus dados técnicos e seções complementares, sem misturar outros ativos.

### [4:00–5:00] TDD, rastreabilidade e execução

- Mostre `docs/matriz-rastreabilidade.md` e os commits separados de Red, Green e Refactor da fase 3.
- A suíte reúne 18 testes unitários e 22 testes funcionais Selenium.
- Para demonstrar, execute `.\run_tests.ps1` no Windows ou `./run_tests.sh` no Linux. A opção `-Headed` executa com a janela do navegador visível.
- Encerre citando `docs/pendencias.md`, que mantém explícitas as ambiguidades dos requisitos originais.

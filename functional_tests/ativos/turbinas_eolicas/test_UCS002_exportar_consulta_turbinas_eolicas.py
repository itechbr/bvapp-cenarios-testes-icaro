'''
UCS002 — Exportar consulta de turbinas eólicas

Autor: Ícaro Pontes
Disciplina: Verificação, Validação e Teste de Software (VVTS)

Objetivo: Permitir a exportação em lote dos dados de turbinas eólicas resultantes de uma consulta filtrada para arquivos nos formatos CSV e PDF, assegurando a extração integral de todos os registros que atendam aos filtros aplicados, independentemente da página exibida em tela.

Requisitos:
- FEATURE: Exportação de turbinas eólicas (Formatos de exportação; Resultado completo da consulta; Filtros da exportação; Dados do arquivo; Entrega do arquivo; Autorização; Exportação em andamento; Falha na obtenção do arquivo)
- FEATURE-2.1.2.2: Consulta de turbinas eólicas (CA-2.1.2.2.04, CA-2.1.2.2.07)

Ator:
- Administrador do Sistema (usuário autenticado com permissão de consulta e exportação de ativos).
'''

import csv
import io
import unittest

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from functional_tests.base import BaseFunctionalTest, LOCATORS


COLUNAS_OBRIGATORIAS_CSV = [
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


class ExportarConsultaTurbinasEolicasTest(BaseFunctionalTest):

    # ===========================================================
    # 🟢 [FP] - FLUXO PRINCIPAL: EXPORTAÇÃO COLETIVA EM FORMATO CSV
    # ===========================================================

    def test_fp_exportacao_csv(self):
        # 1. O ator acessa a tela de consulta de "Turbinas Eólicas" do BVapp.
        #    A tela exibe a listagem de turbinas eólicas com paginação padrão de 10 registros por página.
        self.browser.get(self.url("listagem"))
        self.assertIn("Turbinas Eólicas", self.find("page_heading").text)

        self.find("tabela_turbinas")
        linhas = self.finds("linhas_tabela")
        self.assertLessEqual(len(linhas), 10, "A listagem deve exibir no máximo 10 registros por página")
        self.assertTrue(self.find("pagination").is_displayed())

        # 2. O ator aplica um filtro na consulta (ex.: Status = "Ativo" e Usina = "Serra do Mel"),
        #    retornando um total de 25 turbinas distribuídas em 3 páginas.
        Select(self.find("status")).select_by_visible_text("Ativo")
        Select(self.find("usina")).select_by_visible_text("Usina Serra do Mel")

        self.find("btn_pesquisar").click()
        self.wait.until(EC.url_contains("status=Ativo"))

        linhas_paginadas = self.finds("linhas_tabela")
        self.assertEqual(len(linhas_paginadas), 10, "A página 1 deve continuar limitada a 10 itens")

        # 3. O ator aciona a opção "Exportar" e seleciona o formato "CSV". [A1][A2][A3][A4][A5]
        btn_csv = self.find("btn_exportar_csv")
        self.assertTrue(btn_csv.is_displayed(), "Botão de exportar CSV deve estar visível")
        href_csv = btn_csv.get_attribute("href")
        self.assertIsNotNone(href_csv)
        self.assertIn("/ativos/turbinas-eolicas/exportar/csv/", href_csv)

        # 4. O sistema processa a requisição, compila os 25 registros correspondentes aos filtros aplicados
        #    e gera o arquivo CSV contendo todas as 13 colunas estruturais obrigatórias [RN1].
        # 5. O sistema inicia automaticamente o download do arquivo CSV nomeado no padrão institucional
        #    e exibe notificação de que o relatório foi gerado com sucesso.
        resposta = self.baixar_com_sessao_browser(href_csv)
        content_type = resposta.headers.get("Content-Type", "")
        content_disposition = resposta.headers.get("Content-Disposition", "")
        conteudo_csv = resposta.read().decode("utf-8-sig")

        self.assertIn("text/csv", content_type)
        self.assertIn("attachment", content_disposition.lower())
        self.assertIn(".csv", content_disposition.lower())

        delimitador = ";" if ";" in conteudo_csv.splitlines()[0] else ","
        leitor = list(csv.reader(io.StringIO(conteudo_csv), delimiter=delimitador))
        self.assertGreaterEqual(len(leitor), 2, "O arquivo CSV deve conter cabeçalho e registros")

        cabecalho = [col.strip() for col in leitor[0]]
        self.assertEqual(
            cabecalho,
            COLUNAS_OBRIGATORIAS_CSV,
            "O CSV deve conter exatamente as 13 colunas obrigatórias na ordem especificada",
        )

        registros_exportados = leitor[1:]
        self.assertEqual(
            len(registros_exportados),
            25,
            "O CSV deve extrair todos os 25 registros filtrados, ignorando a paginação de 10 por página",
        )

    # ===========================================================
    # 🟠 [A1] - EXPORTAÇÃO COLETIVA EM FORMATO PDF CONSOLIDADO
    # ===========================================================

    def test_a1_exportacao_pdf_consolidado(self):
        # 6. No passo 3, o ator seleciona a opção de formato "PDF (Relatório Consolidado)".
        self.browser.get(self.url("listagem"))
        Select(self.find("status")).select_by_visible_text("Ativo")
        Select(self.find("usina")).select_by_visible_text("Usina Serra do Mel")
        self.find("btn_pesquisar").click()
        self.wait.until(EC.url_contains("status=Ativo"))

        btn_pdf = self.find("btn_exportar_pdf")
        self.assertTrue(btn_pdf.is_displayed(), "Botão de exportar PDF deve estar visível")
        href_pdf = btn_pdf.get_attribute("href")
        self.assertIsNotNone(href_pdf)
        self.assertIn("/ativos/turbinas-eolicas/exportar/pdf/", href_pdf)

        # 7. O sistema renderiza o documento com cabeçalho institucional, data/hora de emissão, resumo quantitativo e paginação dinâmica.
        # 8. O sistema realiza a quebra automática de páginas repetindo o cabeçalho das colunas em cada página impressa.
        # 9. O download do arquivo `.pdf` é iniciado com sucesso no navegador.
        resposta = self.baixar_com_sessao_browser(href_pdf)
        content_type = resposta.headers.get("Content-Type", "")
        content_disposition = resposta.headers.get("Content-Disposition", "")
        conteudo_pdf = resposta.read()

        self.assertIn("application/pdf", content_type)
        self.assertIn("attachment", content_disposition.lower())
        self.assertIn(".pdf", content_disposition.lower())
        self.assertTrue(conteudo_pdf.startswith(b"%PDF"), "O arquivo deve possuir assinatura binária válida %PDF")

    # ===========================================================
    # 🟠 [A2] - EXPORTAÇÃO COM MÚLTIPLOS FILTROS COMBINADOS (AND)
    # ===========================================================

    def test_a2_exportacao_multiplos_filtros_combinados(self):
        # 10. No passo 2, o ator aplica simultaneamente filtros de Fabricante ("Vestas"), Período de Instalação e Potência.
        self.browser.get(self.url("listagem"))
        Select(self.find("fabricante")).select_by_visible_text("Vestas Wind Systems")
        campo_data_inicio = self.find("data_instalacao_inicio")
        campo_data_fim = self.find("data_instalacao_fim")
        self.browser.execute_script("arguments[0].value = '2026-01-01';", campo_data_inicio)
        self.browser.execute_script("arguments[0].value = '2026-12-31';", campo_data_fim)
        self.find("potencia_min").send_keys("2000000")

        # 11. O ator solicita a exportação do relatório.
        self.find("btn_pesquisar").click()
        self.wait.until(EC.url_contains("potencia_min=2000000"))

        btn_csv = self.find("btn_exportar_csv")
        href_csv = btn_csv.get_attribute("href")
        self.assertIn("fabricante=", href_csv)
        self.assertIn("data_instalacao_inicio=2026-01-01", href_csv)
        self.assertIn("data_instalacao_fim=2026-12-31", href_csv)
        self.assertIn("potencia_min=2000000", href_csv)

        # 12. O sistema aplica a operação lógica AND entre todos os critérios e gera o arquivo
        #     contendo estritamente os registros que atendem a todas as condições informadas.
        resposta = self.baixar_com_sessao_browser(href_csv)
        conteudo_csv = resposta.read().decode("utf-8-sig")
        delimitador = ";" if ";" in conteudo_csv.splitlines()[0] else ","
        leitor = list(csv.DictReader(io.StringIO(conteudo_csv), delimiter=delimitador))

        self.assertGreater(len(leitor), 0, "Deve haver registros que satisfaçam todos os critérios combinados")
        for linha in leitor:
            self.assertIn("Vestas", linha["Fabricante"])
            self.assertGreaterEqual(float(linha["Potência"]), 2000000)
            self.assertGreaterEqual(linha["Data de Instalação"], "2026-01-01")
            self.assertLessEqual(linha["Data de Instalação"], "2026-12-31")

    # ===========================================================
    # 🟠 [A3] - TENTATIVA DE EXPORTAÇÃO COM CONSULTA VAZIA
    # ===========================================================

    def test_a3_tentativa_exportacao_consulta_vazia(self):
        # 13. No passo 2, o ator aplica filtros que não retornam nenhum ativo cadastrado na base (0 registros encontrados).
        self.browser.get(self.url("listagem"))
        campo_busca = self.find("busca")
        campo_busca.clear()
        campo_busca.send_keys("SERIE-INEXISTENTE-XYZ-999")
        self.find("btn_pesquisar").click()
        self.wait.until(EC.url_contains("busca=SERIE-INEXISTENTE-XYZ-999"))

        # 14. O ator tenta acionar a exportação.
        # 15. O sistema bloqueia a geração do arquivo e exibe a mensagem de aviso:
        #     "Não existem registros para exportação com os filtros aplicados".
        self.browser.get(f"{self.url('exportar_csv')}?busca=SERIE-INEXISTENTE-XYZ-999")
        msg_aviso = self.wait.until(EC.presence_of_element_located(LOCATORS["warning_message"]))
        self.assertIn("Não existem registros para exportação com os filtros aplicados", msg_aviso.text)

    # ===========================================================
    # 🟠 [A4] - TENTATIVA DE EXPORTAÇÃO POR USUÁRIO SEM PERMISSÃO
    # ===========================================================

    def test_a4_tentativa_exportacao_usuario_sem_permissao(self):
        # 16. Um usuário autenticado com perfil restrito (sem permissão de extração de relatórios) tenta acionar a rota de exportação.
        self.autenticar_como("usuario_sem_permissao")

        # 17. O sistema intercepta o acesso não autorizado, bloqueia a operação e retorna resposta HTTP 403 Forbidden.
        self.browser.get(self.url("exportar_csv"))
        conteudo_corpo = self.find("body").text
        self.assertTrue(
            "403" in conteudo_corpo or "permissão" in conteudo_corpo.lower() or "acesso negado" in conteudo_corpo.lower(),
            "Usuário sem permissão deve receber resposta HTTP 403 Forbidden",
        )

    # ===========================================================
    # 🟠 [A5] - BLOQUEIO DURANTE PROCESSAMENTO E TRATAMENTO DE CONCORRÊNCIA / FALHA
    # ===========================================================

    def test_a5_bloqueio_processamento_e_tratamento_falha(self):
        # 18. Ao acionar a exportação no passo 3, o sistema desabilita temporariamente o controle na interface ("Gerando arquivo...") para evitar duplo clique acidental.
        self.browser.get(self.url("listagem"))
        btn_csv = self.find("btn_exportar_csv")
        self.assertTrue(btn_csv.is_displayed())

        # 19. O usuário tenta clicar repetidamente durante o processamento; o sistema ignora os acionamentos repetidos.
        btn_csv.click()
        texto_ou_estado = (
            btn_csv.text
            + " "
            + (btn_csv.get_attribute("data-loading-text") or "")
            + " "
            + (btn_csv.get_attribute("onclick") or "")
        ).lower()
        self.assertTrue(
            "gerando arquivo" in texto_ou_estado or btn_csv.get_attribute("disabled") is not None,
            "O controle deve indicar processamento ('Gerando arquivo...') ou ser bloqueado contra duplo clique",
        )

        # 20. Caso ocorra timeout ou interrupção de rede no servidor, o sistema cancela a entrega de arquivos corrompidos,
        #     restaura o botão de exportação e exibe mensagem amigável com orientação para nova tentativa.
        self.browser.get(f"{self.url('exportar_csv')}?simular_falha=1")
        msg_erro = self.wait.until(EC.presence_of_element_located(LOCATORS["error_message"]))
        self.assertTrue(msg_erro.is_displayed(), "Deve exibir mensagem amigável orientando nova tentativa em caso de falha")

        self.browser.get(self.url("listagem"))
        btn_restaurado = self.find("btn_exportar_csv")
        self.assertTrue(btn_restaurado.is_enabled(), "O botão de exportação deve permanecer habilitado para nova tentativa")


# 🟣 [RN1] - REGRAS DE NEGÓCIO DA EXPORTAÇÃO COLETIVA
# ---------------------------------------------------------------

# - O arquivo exportado deve incluir todos os registros que atendam aos filtros ativos, independentemente da página em que o usuário se encontra.
# - O arquivo CSV deve conter obrigatoriamente as 13 colunas: Número de Série, Potência, Modelo, Fabricante, Fornecedor, Usina, Inversor, Posse, Situação, Garantia de Compra, Garantia de Instalação, Data de Instalação e Data de Entrada em Operação.
# - A exportação em PDF coletivo deve conter cabeçalho institucional, paginação numerada sequencialmente e resumo de filtros.
# - Consultas com zero resultados não devem gerar arquivos em branco sem aviso explicativo ao usuário.
# - O controle de solicitação deve ser bloqueado durante o processamento para garantir a idempotência da requisição.

if __name__ == "__main__":
    unittest.main()

'''
UCS003 — Exportar ficha técnica individual de turbina eólica

Objetivo: Permitir a exportação da ficha técnica individual e completa de uma turbina eólica selecionada para um documento em formato PDF, consolidando parâmetros técnicos de engenharia, datas contratuais, prazos de garantia e vínculos patrimoniais específicos do ativo.

Requisitos:
- FEATURE: Exportação de turbinas eólicas (Arquivo individual; Registro individual indisponível; Entrega do arquivo; Autorização)
- FEATURE-2.1.2.2: Consulta de turbinas eólicas (US #28740 - Detalhamento da turbina eólica)

Ator:
- Usuário autenticado com permissão de visualização detalhada de ativos.
'''

import os
import unittest
import urllib.error
import urllib.request

try:
    from django.contrib.staticfiles.testing import StaticLiveServerTestCase
    BaseTestCase = StaticLiveServerTestCase
except ImportError:
    BaseTestCase = unittest.TestCase

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class ExportarFichaIndividualTurbinaTest(BaseTestCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if not hasattr(cls, 'live_server_url'):
            cls.live_server_url = os.environ.get('LIVE_SERVER_URL', 'http://localhost:8000')

    def setUp(self):
        options = webdriver.ChromeOptions()
        if os.environ.get('HEADLESS', '0') == '1':
            options.add_argument('--headless=new')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        self.browser = webdriver.Chrome(options=options)
        self.browser.implicitly_wait(3)
        self.addCleanup(self.browser.quit)
        try:
            urllib.request.urlopen(f"{self.live_server_url}/reset/", timeout=2)
        except Exception:
            pass

    def _baixar_com_sessao_browser(self, url):
        """Executa requisição HTTP autenticada reaproveitando os cookies da sessão atual do Selenium."""
        cookies = self.browser.get_cookies()
        cookie_header = "; ".join(f"{c['name']}={c['value']}" for c in cookies)
        req = urllib.request.Request(url)
        if cookie_header:
            req.add_header("Cookie", cookie_header)
        return urllib.request.urlopen(req, timeout=5)

    # ===========================================================
    # 🟢 [FP] - FLUXO PRINCIPAL: EXPORTAÇÃO DE FICHA TÉCNICA INDIVIDUAL EM PDF
    # ===========================================================

    def test_fp_exportar_ficha_tecnica_individual_pdf(self):
        # 1. O ator acessa a listagem de turbinas eólicas e clica sobre o registro da turbina "TUR-EOL-001".
        #    O sistema carrega a tela de detalhamento técnico do ativo.
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/")
        linha_turbina = self.browser.find_element(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")
        btn_detalhes = linha_turbina.find_element(By.CSS_SELECTOR, ".btn-detalhes, a[title='Visualizar Detalhes']")
        btn_detalhes.click()

        self.assertIn("Detalhes da Turbina Eólica", self.browser.find_element(By.TAG_NAME, "h1").text)

        # 2. O ator confere a exibição dos dados técnicos completos da turbina:
        #    potência nominal, rotor, torre, fabricante, fornecedor, garantias e usina associada.
        conteudo_detalhes = self.browser.find_element(By.ID, "detalhes-turbina").text
        self.assertIn("TUR-EOL-001", conteudo_detalhes)
        self.assertIn("2000000", conteudo_detalhes)
        self.assertIn("Rotor", conteudo_detalhes)
        self.assertIn("Torre", conteudo_detalhes)
        self.assertIn("Vestas Wind Systems", conteudo_detalhes)
        self.assertIn("Vestas do Brasil", conteudo_detalhes)
        self.assertIn("Garantia", conteudo_detalhes)
        self.assertIn("Usina Serra do Mel", conteudo_detalhes)
        self.assertIn("INV-001", conteudo_detalhes)

        # 3. O ator clica no botão "Exportar Ficha Técnica (PDF)". [A1][A2][A3]
        btn_ficha_pdf = self.browser.find_element(By.ID, "btn-exportar-ficha-pdf")
        self.assertTrue(btn_ficha_pdf.is_displayed(), "O botão 'Exportar Ficha Técnica (PDF)' deve estar visível")
        self.assertIn("Exportar Ficha Técnica (PDF)", btn_ficha_pdf.text)

        href_pdf = btn_ficha_pdf.get_attribute("href")
        self.assertIsNotNone(href_pdf)
        self.assertIn("/ativos/turbinas-eolicas/TUR-EOL-001/exportar/pdf/", href_pdf)

        # 4. O sistema processa o documento diagramado contendo exclusivamente as informações da turbina "TUR-EOL-001",
        #    com o respectivo Número de Série em destaque no cabeçalho [RN1].
        # 5. O sistema inicia automaticamente o download do arquivo nomeado no padrão `ficha_tecnica_TUR-EOL-001.pdf`
        #    e mantém o usuário na tela de detalhes.
        resposta = self._baixar_com_sessao_browser(href_pdf)
        content_type = resposta.headers.get("Content-Type", "")
        content_disposition = resposta.headers.get("Content-Disposition", "")
        pdf_bytes = resposta.read()

        self.assertIn("application/pdf", content_type)
        self.assertIn("attachment", content_disposition.lower())
        self.assertIn("ficha_tecnica_TUR-EOL-001.pdf", content_disposition)
        self.assertTrue(pdf_bytes.startswith(b"%PDF"), "O arquivo gerado deve possuir assinatura binária válida %PDF")

        texto_pdf = pdf_bytes.decode("latin-1", errors="ignore")
        self.assertIn("TUR-EOL-001", texto_pdf)
        self.assertIn("Usina Serra do Mel", texto_pdf)
        self.assertIn("INV-001", texto_pdf)
        self.assertIn("2000000", texto_pdf)
        self.assertNotIn("TUR-EOL-HIST-002", texto_pdf, "A ficha individual não deve conter dados de outros ativos")
        self.assertNotIn("TUR-EOL-JA-CADASTRADO", texto_pdf, "A ficha individual não deve conter dados de outros ativos")

        # Confirma permanência na tela de detalhes
        self.assertIn("/ativos/turbinas-eolicas/TUR-EOL-001/", self.browser.current_url)
        self.assertIn("Detalhes da Turbina Eólica", self.browser.find_element(By.TAG_NAME, "h1").text)

    # ===========================================================
    # 🟠 [A1] - EXPORTAÇÃO DE FICHA TÉCNICA COM SEÇÕES COMPLEMENTARES
    # ===========================================================

    def test_a1_exportacao_ficha_com_secoes_complementares(self):
        # 6. No passo 1, o ator seleciona uma turbina eólica que possui histórico de manutenção,
        #    ordens de serviço e cooperados vinculados.
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/")
        linha_com_historico = self.browser.find_element(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-HIST-002']")
        linha_com_historico.find_element(By.CSS_SELECTOR, ".btn-detalhes, a[title='Visualizar Detalhes']").click()

        self.assertIn("Detalhes da Turbina Eólica", self.browser.find_element(By.TAG_NAME, "h1").text)

        # 7. O ator clica em "Exportar Ficha Técnica (PDF)".
        btn_ficha_pdf = self.browser.find_element(By.ID, "btn-exportar-ficha-pdf")
        href_pdf = btn_ficha_pdf.get_attribute("href")
        self.assertIn("/ativos/turbinas-eolicas/TUR-EOL-HIST-002/exportar/pdf/", href_pdf)

        # 8. O sistema inclui na ficha as seções complementares de histórico operacional e cooperativa,
        #    sem mesclar dados de nenhum outro equipamento.
        resposta = self._baixar_com_sessao_browser(href_pdf)
        self.assertIn("application/pdf", resposta.headers.get("Content-Type", ""))
        self.assertIn("ficha_tecnica_TUR-EOL-HIST-002.pdf", resposta.headers.get("Content-Disposition", ""))

        pdf_bytes = resposta.read()
        self.assertTrue(pdf_bytes.startswith(b"%PDF"))
        texto_pdf = pdf_bytes.decode("latin-1", errors="ignore")

        self.assertIn("TUR-EOL-HIST-002", texto_pdf)
        self.assertIn("HISTORICO OPERACIONAL", texto_pdf.upper())
        self.assertIn("COOPERATIVA", texto_pdf.upper())
        self.assertNotIn("TUR-EOL-001", texto_pdf, "Não deve mesclar dados de outro equipamento")

    # ===========================================================
    # 🟠 [A2] - TENTATIVA DE EXPORTAÇÃO DE ATIVO INEXISTENTE OU RECÉM-EXCLUÍDO
    # ===========================================================

    def test_a2_tentativa_exportacao_ativo_inexistente_ou_excluido(self):
        # 9. O ator tenta acessar a exportação da ficha técnica informando diretamente na URL
        #    um identificador de turbina que foi previamente excluído ou que não existe na base.
        url_inexistente = f"{self.live_server_url}/ativos/turbinas-eolicas/TUR-EOL-INEXISTENTE-999/exportar/pdf/"
        self.browser.get(url_inexistente)

        # 10. O sistema verifica a inexistência do ativo, bloqueia a geração do PDF e exibe a mensagem de erro:
        #     "O ativo solicitado não foi encontrado ou está indisponível para exportação".
        msg_erro = WebDriverWait(self.browser, 5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".alert-danger, .alert-warning, #mensagem-erro"))
        )
        self.assertIn(
            "O ativo solicitado não foi encontrado ou está indisponível para exportação",
            msg_erro.text
        )

    # ===========================================================
    # 🟠 [A3] - TENTATIVA DE EXPORTAÇÃO INDIVIDUAL POR USUÁRIO SEM PERMISSÃO
    # ===========================================================

    def test_a3_tentativa_exportacao_individual_usuario_sem_permissao(self):
        # 11. Um usuário com permissão restrita tenta acessar a rota de exportação individual de um ativo protegido.
        self.browser.get(f"{self.live_server_url}/logout/")
        self.browser.get(f"{self.live_server_url}/login/")
        self.browser.find_element(By.NAME, "username").send_keys("usuario_sem_permissao")
        self.browser.find_element(By.NAME, "password").send_keys("senha123")
        self.browser.find_element(By.ID, "btn-login").click()
        WebDriverWait(self.browser, 5).until(EC.url_contains("/ativos/turbinas-eolicas/"))

        # 12. O sistema bloqueia a extração e apresenta notificação de acesso negado (HTTP 403 Forbidden).
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/TUR-EOL-001/exportar/pdf/")
        conteudo_corpo = self.browser.find_element(By.TAG_NAME, "body").text
        self.assertTrue(
            "403" in conteudo_corpo or "permissão" in conteudo_corpo.lower() or "acesso negado" in conteudo_corpo.lower(),
            "O sistema deve bloquear a extração e retornar HTTP 403 Forbidden"
        )


# 🟣 [RN1] - REGRAS DE NEGÓCIO DA FICHA TÉCNICA INDIVIDUAL
# ---------------------------------------------------------------

# - A exportação individual de ativos é realizada obrigatoriamente no formato PDF diagramado.
# - A ficha técnica deve representar com estrita exclusividade a turbina selecionada, sendo vedada a inclusão de dados residuais de outros ativos.
# - O documento deve apresentar em destaque: Número de Série, Usina, Inversor associado, Potência Nominal e datas de compra, instalação e operação com os respectivos prazos de garantia.
# - Identificadores inexistentes ou desativados permanentemente não devem produzir documentos vazios.

if __name__ == "__main__":
    unittest.main()
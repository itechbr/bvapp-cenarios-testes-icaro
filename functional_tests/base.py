"""
Infraestrutura compartilhada de testes funcionais (Selenium + Django StaticLiveServerTestCase).

Autor: Ícaro Pontes
Disciplina: Verificação, Validação e Teste de Software (VVTS)
Módulo: Gestão de Ativos — Turbinas Eólicas (EPIC 2.1.2)
"""

import os
import tempfile
import urllib.request
from pathlib import Path

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# Rotas centralizadas da aplicação (convenção de observação da Aula 06B)
ROUTE_PATHS = {
    "listagem": "/ativos/turbinas-eolicas/",
    "nova": "/ativos/turbinas-eolicas/nova/",
    "login": "/login/",
    "logout": "/logout/",
    "reset": "/reset/",
    "exportar_csv": "/ativos/turbinas-eolicas/exportar/csv/",
    "exportar_pdf": "/ativos/turbinas-eolicas/exportar/pdf/",
}

# Localizadores centralizados (separação entre requisitos e seletores HTML - Aula 06B)
LOCATORS = {
    # Navegação e cabeçalhos
    "page_heading": (By.TAG_NAME, "h1"),
    "body": (By.TAG_NAME, "body"),
    # Feedback e validação
    "success_message": (By.CSS_SELECTOR, ".alert-success, #mensagem-sucesso"),
    "warning_message": (By.CSS_SELECTOR, ".alert-warning, .alert-danger, #mensagem-aviso"),
    "error_message": (By.CSS_SELECTOR, ".alert-danger, .alert-warning, #mensagem-erro"),
    "validation_errors": (By.CSS_SELECTOR, ".invalid-feedback, .error-message, .alert-danger"),
    "invalid_inputs": (By.CSS_SELECTOR, ".is-invalid, :invalid, input:required:invalid"),
    # Listagem e filtros
    "tabela_turbinas": (By.ID, "tabela-turbinas"),
    "linhas_tabela": (By.CSS_SELECTOR, "#tabela-turbinas tbody tr"),
    "pagination": (By.CLASS_NAME, "pagination"),
    "busca": (By.NAME, "busca"),
    "status": (By.NAME, "status"),
    "usina": (By.NAME, "usina"),
    "fabricante": (By.NAME, "fabricante"),
    "data_instalacao_inicio": (By.NAME, "data_instalacao_inicio"),
    "data_instalacao_fim": (By.NAME, "data_instalacao_fim"),
    "potencia_min": (By.NAME, "potencia_min"),
    "btn_pesquisar": (By.ID, "btn-pesquisar"),
    "btn_nova_turbina": (By.ID, "btn-nova-turbina"),
    "btn_exportar_csv": (By.ID, "btn-exportar-csv"),
    "btn_exportar_pdf": (By.ID, "btn-exportar-pdf"),
    # Formulário de cadastro/edição
    "numero_serie": (By.NAME, "numero_serie"),
    "potencia_nominal": (By.NAME, "potencia_nominal"),
    "inversor": (By.NAME, "inversor"),
    "modelo": (By.NAME, "modelo"),
    "fornecedor": (By.NAME, "fornecedor"),
    "data_compra": (By.NAME, "data_compra"),
    "garantia_compra": (By.NAME, "garantia_compra"),
    "data_instalacao": (By.NAME, "data_instalacao"),
    "garantia_instalacao": (By.NAME, "garantia_instalacao"),
    "data_operacao": (By.NAME, "data_operacao"),
    "btn_salvar": (By.ID, "btn-salvar"),
    # Detalhes e ficha individual
    "detalhes_turbina": (By.ID, "detalhes-turbina"),
    "btn_exportar_ficha_pdf": (By.ID, "btn-exportar-ficha-pdf"),
    # Modais de status e exclusão
    "modal_alterar_status": (By.ID, "modal-alterar-status"),
    "btn_confirmar_status": (By.ID, "btn-confirmar-status"),
    "btn_cancelar_status": (By.ID, "btn-cancelar-status"),
    "modal_confirmacao_exclusao": (By.ID, "modal-confirmacao-exclusao"),
    "btn_confirmar_exclusao": (By.ID, "btn-confirmar-exclusao"),
    "btn_cancelar_exclusao": (By.ID, "btn-cancelar-exclusao"),
    # Login
    "username": (By.NAME, "username"),
    "password": (By.NAME, "password"),
    "btn_login": (By.ID, "btn-login"),
}


def build_webdriver():
    """Inicializa o Selenium WebDriver respeitando variáveis de ambiente."""
    browser_name = os.environ.get("SELENIUM_BROWSER", "chrome").lower()
    headless_env = os.environ.get("HEADLESS", os.environ.get("SELENIUM_HEADLESS", "0")).lower()
    is_headless = headless_env in ("1", "true", "yes")

    if browser_name == "firefox":
        options = webdriver.FirefoxOptions()
        if is_headless:
            options.add_argument("-headless")
        return webdriver.Firefox(options=options)

    options = webdriver.ChromeOptions()
    if is_headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    return webdriver.Chrome(options=options)


class BaseFunctionalTest(StaticLiveServerTestCase):
    """Classe base reutilizável para os testes funcionais em Selenium."""

    WAIT_TIMEOUT = int(os.environ.get("SELENIUM_TIMEOUT", "5"))
    IMPLICIT_WAIT = int(os.environ.get("SELENIUM_IMPLICIT_WAIT", "2"))

    @classmethod
    def setUpClass(cls):
        cls._temp_dir = tempfile.TemporaryDirectory(prefix="bvapp_ft_")
        cls._test_json_path = Path(cls._temp_dir.name) / "turbinas_test.json"
        cls._settings_override = override_settings(TURBINAS_DATA_FILE=cls._test_json_path)
        cls._settings_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            cls._settings_override.disable()
            cls._temp_dir.cleanup()

    def setUp(self):
        super().setUp()
        self.browser = build_webdriver()
        self.browser.implicitly_wait(self.IMPLICIT_WAIT)
        self.wait = WebDriverWait(self.browser, self.WAIT_TIMEOUT)
        self.addCleanup(self.browser.quit)
        self.resetar_base()

    def url(self, route_key_or_path: str) -> str:
        """Retorna a URL completa a partir da chave em ROUTE_PATHS ou caminho relativo."""
        path = ROUTE_PATHS.get(route_key_or_path, route_key_or_path)
        return f"{self.live_server_url}{path}"

    def find(self, locator_key: str):
        """Localiza elemento usando o mapa centralizado LOCATORS."""
        return self.browser.find_element(*LOCATORS[locator_key])

    def finds(self, locator_key: str):
        """Localiza lista de elementos usando o mapa centralizado LOCATORS."""
        return self.browser.find_elements(*LOCATORS[locator_key])

    def resetar_base(self):
        """Reinicia o estado dos dados de teste no servidor em execução."""
        try:
            urllib.request.urlopen(self.url("reset"), timeout=2)
        except Exception:
            pass

    def autenticar_como(self, username: str, password: str = "senha123"):
        """Executa logout e login no sistema com o perfil informado."""
        self.browser.get(self.url("logout"))
        self.browser.get(self.url("login"))
        self.find("username").send_keys(username)
        self.find("password").send_keys(password)
        self.find("btn_login").click()
        self.wait.until(EC.url_contains(ROUTE_PATHS["listagem"]))

    def baixar_com_sessao_browser(self, target_url: str):
        """Executa requisição HTTP reaproveitando cookies de sessão do navegador."""
        cookies = self.browser.get_cookies()
        cookie_header = "; ".join(f"{c['name']}={c['value']}" for c in cookies)
        req = urllib.request.Request(target_url)
        if cookie_header:
            req.add_header("Cookie", cookie_header)
        return urllib.request.urlopen(req, timeout=5)

'''
UCS001 — Manter turbinas eólicas

Objetivo: Permitir que o usuário possa cadastrar, consultar, atualizar e excluir turbinas eólicas no BVapp, integrando todo o ciclo de vida do ativo em um único cenário de CRUD com seus respectivos fluxos alternativos.

Requisitos:
- FEATURE-2.1.2.1: Inclusão de turbinas eólicas (CA-2.1.2.1.01 a CA-2.1.2.1.19)
- FEATURE-2.1.2.2: Consulta de turbinas eólicas (CA-2.1.2.2.01 a CA-2.1.2.2.13 e US #28740)
- FEATURE-2.1.2.3: Atualização de turbinas eólicas (CA-2.1.2.3.01 a CA-2.1.2.3.14 e US #29056)
- FEATURE-2.1.2.4: Exclusão de turbinas eólicas (CA-2.1.2.4.01 a CA-2.1.2.4.06)

Ator:
- Usuário autenticado com permissão de gestão de ativos.
'''

import os
import sys
import unittest

try:
    from django.contrib.staticfiles.testing import StaticLiveServerTestCase
    BaseTestCase = StaticLiveServerTestCase
except ImportError:
    BaseTestCase = unittest.TestCase

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException


class ManterTurbinasEolicasTest(BaseTestCase):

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
            import urllib.request
            urllib.request.urlopen(f"{self.live_server_url}/reset/", timeout=2)
        except Exception:
            pass

    def test_crud_completo_turbina_eolica(self):
        # 🟢 [FP] - FLUXO PRINCIPAL: INCLUIR TURBINA EÓLICA
        # ---------------------------------------------------------------

        # 1. O ator acessa o menu "Gestão de Ativos" -> "Turbinas Eólicas" e clica no botão "Nova Turbina Eólica".
        #    O sistema exibe o formulário de cadastro de turbinas eólicas contendo os campos:
        #    - Número de Série / Identificador (obrigatório)
        #    - Potência Nominal em Watts (obrigatório)
        #    - Inversor associado (obrigatório)
        #    - Modelo (obrigatório)
        #    - Fornecedor (obrigatório)
        #    - Fabricante
        #    - Usina / Parque Eólico (herdada do Inversor)
        #    - Status (padrão: "Ativo")
        #    - Seção de Datas e Garantias (compra, instalação e entrada em operação)
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/")
        btn_nova_turbina = self.browser.find_element(By.ID, "btn-nova-turbina")
        btn_nova_turbina.click()

        self.assertIn("Cadastro de Turbina Eólica", self.browser.find_element(By.TAG_NAME, "h1").text)

        campo_serie = self.browser.find_element(By.NAME, "numero_serie")
        self.assertTrue(campo_serie.is_displayed())
        self.assertEqual(campo_serie.get_attribute("required"), "true")

        campo_potencia = self.browser.find_element(By.NAME, "potencia_nominal")
        self.assertTrue(campo_potencia.is_displayed())
        self.assertEqual(campo_potencia.get_attribute("required"), "true")

        campo_inversor = self.browser.find_element(By.NAME, "inversor")
        self.assertTrue(campo_inversor.is_displayed())
        self.assertEqual(campo_inversor.get_attribute("required"), "true")

        campo_modelo = self.browser.find_element(By.NAME, "modelo")
        self.assertTrue(campo_modelo.is_displayed())
        self.assertEqual(campo_modelo.get_attribute("required"), "true")

        campo_fornecedor = self.browser.find_element(By.NAME, "fornecedor")
        self.assertTrue(campo_fornecedor.is_displayed())
        self.assertEqual(campo_fornecedor.get_attribute("required"), "true")

        campo_fabricante = self.browser.find_element(By.NAME, "fabricante")
        self.assertTrue(campo_fabricante.is_displayed())

        campo_usina = self.browser.find_element(By.NAME, "usina")
        self.assertTrue(campo_usina.is_displayed())
        self.assertTrue(campo_usina.get_attribute("readonly") or campo_usina.get_attribute("disabled"))

        campo_status = Select(self.browser.find_element(By.NAME, "status"))
        self.assertEqual(campo_status.first_selected_option.text.strip(), "Ativo")

        self.assertTrue(self.browser.find_element(By.NAME, "data_compra").is_displayed())
        self.assertTrue(self.browser.find_element(By.NAME, "garantia_compra").is_displayed())
        self.assertTrue(self.browser.find_element(By.NAME, "data_instalacao").is_displayed())
        self.assertTrue(self.browser.find_element(By.NAME, "garantia_instalacao").is_displayed())
        self.assertTrue(self.browser.find_element(By.NAME, "data_operacao").is_displayed())

        # 2. O ator preenche os campos do formulário com dados válidos:
        #    - Número de Série: "TUR-EOL-001"
        #    - Potência Nominal: "2000000" (2 MW)
        #    - Inversor: seleciona "INV-001" (vinculado à Usina Serra do Mel)
        #    - Modelo: seleciona "Vestas V150"
        #    - Fornecedor: seleciona "Vestas do Brasil"
        #    - Fabricante: seleciona "Vestas Wind Systems"
        #    - Data de Compra: "10/01/2026"
        #    - Garantia de Compra: "24" (meses)
        #    - Data de Instalação: "15/02/2026"
        #    - Garantia de Instalação: "12" (meses)
        #    - Data de Entrada em Operação: "01/03/2026"
        #    - Status: mantém o valor padrão "Ativo" [A4][A5][A6][A7][A8][A9]
        campo_serie.send_keys("TUR-EOL-001")
        campo_potencia.send_keys("2000000")
        Select(campo_inversor).select_by_visible_text("INV-001")
        self.assertEqual(campo_usina.get_attribute("value").strip(), "Usina Serra do Mel")

        Select(campo_modelo).select_by_visible_text("Vestas V150")
        Select(campo_fornecedor).select_by_visible_text("Vestas do Brasil")

        campo_fabricante_elem = self.browser.find_element(By.NAME, "fabricante")
        if campo_fabricante_elem.tag_name == "select":
            Select(campo_fabricante_elem).select_by_visible_text("Vestas Wind Systems")
        else:
            campo_fabricante_elem.send_keys("Vestas Wind Systems")

        self.browser.find_element(By.NAME, "data_compra").send_keys("2026-01-10")
        self.browser.find_element(By.NAME, "garantia_compra").send_keys("24")
        self.browser.find_element(By.NAME, "data_instalacao").send_keys("2026-02-15")
        self.browser.find_element(By.NAME, "garantia_instalacao").send_keys("12")
        self.browser.find_element(By.NAME, "data_operacao").send_keys("2026-03-01")

        # 3. O ator aciona a opção "Salvar". [A1][A2][A3]
        btn_salvar = self.browser.find_element(By.ID, "btn-salvar")
        btn_salvar.click()

        # 4. O sistema valida os campos obrigatórios, confirma a inexistência de duplicidade do número de série,
        #    verifica a compatibilidade da usina e valida a cronologia das datas e prazos de garantia [RN1].
        erros_validacao = self.browser.find_elements(By.CSS_SELECTOR, ".invalid-feedback, .error-message, .alert-danger")
        self.assertEqual(len(erros_validacao), 0, "Não devem ocorrer erros de validação com dados válidos")

        # 5. O sistema grava o registro da nova turbina eólica no banco de dados e exibe a mensagem de sucesso:
        #    "Turbina eólica cadastrada com sucesso".
        mensagem_sucesso = self.browser.find_element(By.CSS_SELECTOR, ".alert-success, #mensagem-sucesso")
        self.assertIn("Turbina eólica cadastrada com sucesso", mensagem_sucesso.text)

        # 🟠 [A1] - CONSULTAR TURBINA EÓLICA
        # ---------------------------------------------------------------

        # 6. O ator necessita localizar uma turbina eólica cadastrada e acessa a página "Listagem de Turbinas Eólicas".
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/")
        self.assertIn("Listagem de Turbinas Eólicas", self.browser.find_element(By.TAG_NAME, "h1").text)

        # 7. O sistema exibe a listagem contendo os registros de turbinas eólicas com paginação de até 10 itens por página.
        tabela = self.browser.find_element(By.ID, "tabela-turbinas")
        linhas = tabela.find_elements(By.CSS_SELECTOR, "tbody tr")
        self.assertLessEqual(len(linhas), 10, "A tabela deve exibir no máximo 10 itens por página")
        self.assertTrue(self.browser.find_element(By.CLASS_NAME, "pagination").is_displayed())

        # 8. O ator informa o filtro de busca desejado (ex.: Número de Série "TUR-EOL-001" ou Modelo "Vestas V150") e clica em "Pesquisar".
        campo_pesquisa = self.browser.find_element(By.NAME, "busca")
        campo_pesquisa.clear()
        campo_pesquisa.send_keys("TUR-EOL-001")
        btn_pesquisar = self.browser.find_element(By.ID, "btn-pesquisar")
        btn_pesquisar.click()
        WebDriverWait(self.browser, 5).until(EC.url_contains("busca=TUR-EOL-001"))

        # 9. O sistema filtra e apresenta na tabela o registro correspondente com os dados cadastrados.
        linha_turbina = self.browser.find_element(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")
        self.assertIn("TUR-EOL-001", linha_turbina.text)
        self.assertIn("Vestas V150", linha_turbina.text)
        self.assertIn("Ativo", linha_turbina.text)

        # 10. O ator aciona a opção "Visualizar Detalhes" da turbina.
        btn_detalhes = linha_turbina.find_element(By.CSS_SELECTOR, ".btn-detalhes, a[title='Visualizar Detalhes']")
        btn_detalhes.click()

        # 11. O sistema exibe a tela de detalhamento técnico confirmando todos os campos, garantias calculadas e vínculos com o inversor e a usina.
        self.assertIn("Detalhes da Turbina Eólica", self.browser.find_element(By.TAG_NAME, "h1").text)
        conteudo_detalhes = self.browser.find_element(By.ID, "detalhes-turbina").text
        self.assertIn("TUR-EOL-001", conteudo_detalhes)
        self.assertIn("2000000", conteudo_detalhes)
        self.assertIn("INV-001", conteudo_detalhes)
        self.assertIn("Usina Serra do Mel", conteudo_detalhes)
        self.assertIn("Vestas V150", conteudo_detalhes)
        self.assertIn("Vestas do Brasil", conteudo_detalhes)
        self.assertIn("Ativo", conteudo_detalhes)

        # 🟠 [A2] - ATUALIZAR / EDITAR TURBINA EÓLICA
        # ---------------------------------------------------------------

        # 12. O ator executa a consulta [A1] e localiza a turbina "TUR-EOL-001".
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/")
        campo_pesquisa = self.browser.find_element(By.NAME, "busca")
        campo_pesquisa.clear()
        campo_pesquisa.send_keys("TUR-EOL-001")
        self.browser.find_element(By.ID, "btn-pesquisar").click()
        WebDriverWait(self.browser, 5).until(EC.url_contains("busca=TUR-EOL-001"))
        linha_turbina = self.browser.find_element(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")

        # 13. O ator clica na opção "Editar".
        btn_editar = linha_turbina.find_element(By.CSS_SELECTOR, ".btn-editar, a[title='Editar']")
        btn_editar.click()

        # 14. O sistema exibe o formulário de edição com os dados atuais da turbina preenchidos e o campo Número de Série protegido contra alteração.
        self.assertIn("Editar Turbina Eólica", self.browser.find_element(By.TAG_NAME, "h1").text)
        campo_serie_edit = self.browser.find_element(By.NAME, "numero_serie")
        self.assertEqual(campo_serie_edit.get_attribute("value"), "TUR-EOL-001")
        self.assertTrue(campo_serie_edit.get_attribute("readonly") or campo_serie_edit.get_attribute("disabled"))

        campo_potencia_edit = self.browser.find_element(By.NAME, "potencia_nominal")
        self.assertEqual(campo_potencia_edit.get_attribute("value"), "2000000")

        # 15. O ator altera a Potência Nominal para "2500000" (2.5 MW) e o Status para "Em Manutenção" [A10].
        campo_potencia_edit.clear()
        campo_potencia_edit.send_keys("2500000")
        Select(self.browser.find_element(By.NAME, "status")).select_by_visible_text("Em Manutenção")

        # 16. O ator aciona a opção "Salvar".
        self.browser.find_element(By.ID, "btn-salvar").click()

        # 17. O sistema valida os dados alterados [RN1], atualiza o registro e exibe a mensagem:
        #     "Dados da turbina eólica atualizados com sucesso".
        msg_atualizacao = self.browser.find_element(By.CSS_SELECTOR, ".alert-success, #mensagem-sucesso")
        self.assertIn("Dados da turbina eólica atualizados com sucesso", msg_atualizacao.text)

        # 18. O ator retorna à consulta e verifica que os novos valores estão refletidos.
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/")
        campo_pesquisa = self.browser.find_element(By.NAME, "busca")
        campo_pesquisa.clear()
        campo_pesquisa.send_keys("TUR-EOL-001")
        self.browser.find_element(By.ID, "btn-pesquisar").click()
        WebDriverWait(self.browser, 5).until(EC.url_contains("busca=TUR-EOL-001"))
        linha_atualizada = self.browser.find_element(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")
        self.assertIn("2500000", linha_atualizada.text)
        self.assertIn("Em Manutenção", linha_atualizada.text)

        # 🟠 [A3] - EXCLUIR TURBINA EÓLICA
        # ---------------------------------------------------------------

        # 19. O ator executa a consulta [A1], localiza a turbina "TUR-EOL-001" (sem histórico de serviços ou ordens impeditivas vinculadas) e seleciona a opção "Excluir".
        linha_excluir = self.browser.find_element(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")
        btn_excluir = linha_excluir.find_element(By.CSS_SELECTOR, ".btn-excluir, button[title='Excluir']")
        btn_excluir.click()

        # 20. O sistema exibe uma janela modal de confirmação contendo o Número de Série "TUR-EOL-001" e a pergunta se deseja confirmar a exclusão.
        modal = self.browser.find_element(By.ID, "modal-confirmacao-exclusao")
        self.assertTrue(modal.is_displayed())
        self.assertIn("TUR-EOL-001", modal.text)
        self.assertIn("confirmar a exclusão", modal.text.lower())

        # 21. O ator clica em "Confirmar Exclusão" [A12][A13].
        btn_confirmar = modal.find_element(By.ID, "btn-confirmar-exclusao")
        btn_confirmar.click()

        # 22. O sistema remove o registro do ativo do banco de dados e exibe a mensagem de sucesso:
        #     "Turbina eólica removida com sucesso".
        msg_exclusao = self.browser.find_element(By.CSS_SELECTOR, ".alert-success, #mensagem-sucesso")
        self.assertIn("Turbina eólica removida com sucesso", msg_exclusao.text)

        # 23. O ator acessa a listagem e confirma que a turbina "TUR-EOL-001" não é mais exibida.
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/")
        linhas_restantes = self.browser.find_elements(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")
        self.assertEqual(len(linhas_restantes), 0, "A turbina excluída não deve mais constar na listagem")

    def test_a4_tentativa_inclusao_campos_obrigatorios_em_branco(self):
        # 🟠 [A4] - TENTATIVA DE INCLUSÃO COM CAMPOS OBRIGATÓRIOS EM BRANCO
        # ---------------------------------------------------------------

        # 24. No passo 2, o ator deixa de preencher um ou mais campos obrigatórios (ex.: Número de Série ou Potência Nominal em branco).
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/nova/")
        self.browser.find_element(By.NAME, "numero_serie").clear()
        self.browser.find_element(By.NAME, "potencia_nominal").clear()

        # 25. O ator clica em "Salvar".
        self.browser.find_element(By.ID, "btn-salvar").click()

        # 26. O sistema bloqueia a gravação, destaca os campos obrigatórios em vermelho e exibe a mensagem de validação correspondente.
        campos_invalidos = self.browser.find_elements(By.CSS_SELECTOR, ".is-invalid, :invalid, input:required:invalid")
        self.assertGreater(len(campos_invalidos), 0, "Campos obrigatórios em branco devem ser sinalizados como inválidos")
        msg_erro = self.browser.find_element(By.CSS_SELECTOR, ".invalid-feedback, .alert-danger, .error-message")
        self.assertTrue(msg_erro.is_displayed())

    def test_a5_tentativa_inclusao_numero_serie_duplicado(self):
        # 🟠 [A5] - TENTATIVA DE INCLUSÃO COM NÚMERO DE SÉRIE DUPLICADO
        # ---------------------------------------------------------------

        # 27. No passo 2, o ator informa um Número de Série que já se encontra cadastrado no sistema para outro ativo.
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/nova/")
        self.browser.find_element(By.NAME, "numero_serie").send_keys("TUR-EOL-JA-CADASTRADO")
        self.browser.find_element(By.NAME, "potencia_nominal").send_keys("2000000")
        Select(self.browser.find_element(By.NAME, "inversor")).select_by_index(1)
        Select(self.browser.find_element(By.NAME, "modelo")).select_by_index(1)
        Select(self.browser.find_element(By.NAME, "fornecedor")).select_by_index(1)

        # 28. O ator clica em "Salvar".
        self.browser.find_element(By.ID, "btn-salvar").click()

        # 29. O sistema identifica a duplicidade da chave única e recusa a operação com mensagem:
        #     "O Número de Série informado já está cadastrado para outro ativo".
        msg_erro = self.browser.find_element(By.CSS_SELECTOR, ".invalid-feedback, .alert-danger")
        self.assertIn("O Número de Série informado já está cadastrado para outro ativo", msg_erro.text)

    def test_a6_tentativa_inclusao_potencia_negativa_ou_zerada(self):
        # 🟠 [A6] - TENTATIVA DE INCLUSÃO COM VALOR DE POTÊNCIA NEGATIVO OU ZERADO
        # ---------------------------------------------------------------

        # 30. No passo 2, o ator preenche o campo de Potência Nominal com valor menor ou igual a zero (ex.: "-500").
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/nova/")
        self.browser.find_element(By.NAME, "numero_serie").send_keys("TUR-EOL-POT-INVALIDA")
        self.browser.find_element(By.NAME, "potencia_nominal").send_keys("-500")
        Select(self.browser.find_element(By.NAME, "inversor")).select_by_index(1)
        Select(self.browser.find_element(By.NAME, "modelo")).select_by_index(1)
        Select(self.browser.find_element(By.NAME, "fornecedor")).select_by_index(1)

        # 31. O ator clica em "Salvar".
        self.browser.find_element(By.ID, "btn-salvar").click()

        # 32. O sistema bloqueia o cadastro e informa que a potência deve ser um valor numérico estritamente positivo.
        msg_erro = self.browser.find_element(By.CSS_SELECTOR, ".invalid-feedback, .alert-danger")
        self.assertIn("potência deve ser um valor numérico estritamente positivo", msg_erro.text.lower())

    def test_a7_tentativa_inclusao_datas_cronologicamente_inconsistentes(self):
        # 🟠 [A7] - TENTATIVA DE INCLUSÃO COM DATAS CRONOLOGICAMENTE INCONSISTENTES
        # ---------------------------------------------------------------

        # 33. No passo 2, o ator informa a Data de Instalação anterior à Data de Compra, ou Data de Entrada em Operação anterior à Instalação.
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/nova/")
        self.browser.find_element(By.NAME, "numero_serie").send_keys("TUR-EOL-CRONO-INV")
        self.browser.find_element(By.NAME, "potencia_nominal").send_keys("2000000")
        Select(self.browser.find_element(By.NAME, "inversor")).select_by_index(1)
        Select(self.browser.find_element(By.NAME, "modelo")).select_by_index(1)
        Select(self.browser.find_element(By.NAME, "fornecedor")).select_by_index(1)
        self.browser.find_element(By.NAME, "data_compra").send_keys("2026-06-01")
        self.browser.find_element(By.NAME, "garantia_compra").send_keys("12")
        self.browser.find_element(By.NAME, "data_instalacao").send_keys("2026-01-01")
        self.browser.find_element(By.NAME, "garantia_instalacao").send_keys("12")

        # 34. O ator clica em "Salvar".
        self.browser.find_element(By.ID, "btn-salvar").click()

        # 35. O sistema recusa o salvamento informando que a sequência cronológica das datas deve respeitar: Compra <= Instalação <= Operação.
        msg_erro = self.browser.find_element(By.CSS_SELECTOR, ".invalid-feedback, .alert-danger")
        self.assertIn("sequência cronológica das datas deve respeitar", msg_erro.text)

    def test_a8_tentativa_inclusao_par_garantia_incompleto(self):
        # 🟠 [A8] - TENTATIVA DE INCLUSÃO COM PAR DE GARANTIA INCOMPLETO
        # ---------------------------------------------------------------

        # 36. No passo 2, o ator preenche uma data (compra ou instalação) mas deixa o respectivo prazo de garantia em branco, ou informa garantia negativa.
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/nova/")
        self.browser.find_element(By.NAME, "numero_serie").send_keys("TUR-EOL-GARANTIA-INC")
        self.browser.find_element(By.NAME, "potencia_nominal").send_keys("2000000")
        Select(self.browser.find_element(By.NAME, "inversor")).select_by_index(1)
        Select(self.browser.find_element(By.NAME, "modelo")).select_by_index(1)
        Select(self.browser.find_element(By.NAME, "fornecedor")).select_by_index(1)
        self.browser.find_element(By.NAME, "data_compra").send_keys("2026-01-10")
        self.browser.find_element(By.NAME, "garantia_compra").clear()

        # 37. O ator clica em "Salvar".
        self.browser.find_element(By.ID, "btn-salvar").click()

        # 38. O sistema bloqueia a gravação informando a obrigatoriedade do preenchimento conjunto da data e de sua garantia com valor maior ou igual a zero.
        msg_erro = self.browser.find_element(By.CSS_SELECTOR, ".invalid-feedback, .alert-danger")
        self.assertIn("obrigatoriedade do preenchimento conjunto da data e de sua garantia", msg_erro.text.lower())

    def test_a9_tentativa_cadastro_inversor_inativo_ou_usina_incompativel(self):
        # 🟠 [A9] - TENTATIVA DE CADASTRO COM INVERSOR INATIVO OU USINA INCOMPATÍVEL
        # ---------------------------------------------------------------

        # 39. No passo 2, o ator seleciona um Inversor cujo status esteja "Inativo" ou que pertença a uma Usina diferente da informada.
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/nova/")
        campo_inversor = Select(self.browser.find_element(By.NAME, "inversor"))
        opcao_inativa = self.browser.find_element(By.CSS_SELECTOR, "select[name='inversor'] option[data-status='inativo']")
        campo_inversor.select_by_value(opcao_inativa.get_attribute("value"))

        # 40. O ator clica em "Salvar".
        self.browser.find_element(By.ID, "btn-salvar").click()

        # 41. O sistema bloqueia o vínculo informando que o inversor selecionado se encontra indisponível.
        msg_erro = self.browser.find_element(By.CSS_SELECTOR, ".invalid-feedback, .alert-danger")
        self.assertIn("inversor selecionado se encontra indisponível", msg_erro.text.lower())

    def test_a10_alteracao_rapida_status_operacional_com_confirmacao(self):
        # 🟠 [A10] - ALTERAÇÃO RÁPIDA DE STATUS OPERACIONAL COM CONFIRMAÇÃO
        # ---------------------------------------------------------------

        # 42. Na listagem de turbinas, o ator aciona a alteração direta de status de uma turbina de "Ativo" para "Inativo".
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/")
        linha_turbina = self.browser.find_element(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")
        btn_status = linha_turbina.find_element(By.CSS_SELECTOR, ".btn-alterar-status")
        btn_status.click()

        # 43. O sistema abre diálogo de confirmação exibindo o número de série e o status solicitado.
        modal_status = self.browser.find_element(By.ID, "modal-alterar-status")
        self.assertTrue(modal_status.is_displayed())
        self.assertIn("TUR-EOL-001", modal_status.text)
        self.assertIn("Inativo", modal_status.text)

        # 44. O ator confirma a alteração.
        modal_status.find_element(By.ID, "btn-confirmar-status").click()

        # 45. O sistema atualiza o status para "Inativo" preservando todos os demais atributos cadastrais.
        msg_sucesso = self.browser.find_element(By.CSS_SELECTOR, ".alert-success, #mensagem-sucesso")
        self.assertIn("Status alterado com sucesso", msg_sucesso.text)
        linha_atualizada = self.browser.find_element(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")
        self.assertIn("Inativo", linha_atualizada.text)

    def test_a11_cancelamento_mudanca_status_operacional(self):
        # 🟠 [A11] - CANCELAMENTO DA MUDANÇA DE STATUS OPERACIONAL
        # ---------------------------------------------------------------

        # 46. No passo 43, o ator clica em "Cancelar" na janela de confirmação de status.
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/")
        linha_turbina = self.browser.find_element(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")
        linha_turbina.find_element(By.CSS_SELECTOR, ".btn-alterar-status").click()
        modal_status = self.browser.find_element(By.ID, "modal-alterar-status")
        modal_status.find_element(By.ID, "btn-cancelar-status").click()

        # 47. O sistema fecha a janela sem modificar o status e mantém o estado original da turbina.
        self.assertFalse(modal_status.is_displayed())
        linha_mantida = self.browser.find_element(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")
        self.assertIn("Ativo", linha_mantida.text)

    def test_a12_cancelamento_exclusao(self):
        # 🟠 [A12] - CANCELAMENTO DA EXCLUSÃO
        # ---------------------------------------------------------------

        # 48. No passo 21, o ator clica em "Cancelar" na janela modal de confirmação de exclusão.
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/")
        linha_turbina = self.browser.find_element(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")
        linha_turbina.find_element(By.CSS_SELECTOR, ".btn-excluir").click()
        modal_exclusao = self.browser.find_element(By.ID, "modal-confirmacao-exclusao")
        modal_exclusao.find_element(By.ID, "btn-cancelar-exclusao").click()

        # 49. O sistema fecha a janela modal sem aplicar a remoção e mantém a turbina cadastrada e ativa.
        self.assertFalse(modal_exclusao.is_displayed())
        linha_restante = self.browser.find_elements(By.CSS_SELECTOR, "tr[data-serie='TUR-EOL-001']")
        self.assertEqual(len(linha_restante), 1, "A turbina deve continuar na listagem após o cancelamento da exclusão")

    def test_a13_exclusao_bloqueada_por_historico_ou_ordens_servico_ativas(self):
        # 🟠 [A13] - EXCLUSÃO BLOQUEADA POR HISTÓRICO OU ORDENS DE SERVIÇO ATIVAS
        # ---------------------------------------------------------------

        # 50. O ator tenta excluir uma turbina eólica que possui histórico de ordens de serviço ou registros de manutenção vinculados.
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/")
        linha_com_historico = self.browser.find_element(By.CSS_SELECTOR, "tr[data-has-historico='true']")
        linha_com_historico.find_element(By.CSS_SELECTOR, ".btn-excluir").click()
        modal_exclusao = self.browser.find_element(By.ID, "modal-confirmacao-exclusao")
        modal_exclusao.find_element(By.ID, "btn-confirmar-exclusao").click()

        # 51. O sistema intercepta a exclusão física e impede a operação, informando que ativos com vínculos de serviço não podem ser excluídos definitivamente.
        msg_erro = self.browser.find_element(By.CSS_SELECTOR, ".alert-danger, .alert-warning, #mensagem-erro")
        self.assertIn("não podem ser excluídos definitivamente", msg_erro.text.lower())

    def test_a14_tentativa_operacao_por_usuario_sem_permissao(self):
        # 🟠 [A14] - TENTATIVA DE OPERAÇÃO POR USUÁRIO SEM PERMISSÃO
        # ---------------------------------------------------------------

        # 52. Um usuário sem permissão de administração tenta acionar os formulários de inclusão, edição ou exclusão.
        self.browser.get(f"{self.live_server_url}/logout/")
        self.browser.get(f"{self.live_server_url}/login/")
        self.browser.find_element(By.NAME, "username").send_keys("usuario_sem_permissao")
        self.browser.find_element(By.NAME, "password").send_keys("senha123")
        self.browser.find_element(By.ID, "btn-login").click()
        WebDriverWait(self.browser, 5).until(EC.url_contains("/ativos/turbinas-eolicas/"))
        self.browser.get(f"{self.live_server_url}/ativos/turbinas-eolicas/nova/")

        # 53. O sistema bloqueia a ação e exibe mensagem de autorização insuficiente (HTTP 403 Forbidden).
        conteudo_corpo = self.browser.find_element(By.TAG_NAME, "body").text
        self.assertTrue(
            "403" in conteudo_corpo or "permissão" in conteudo_corpo.lower() or "acesso negado" in conteudo_corpo.lower(),
            "O sistema deve retornar 403 Forbidden ou mensagem de permissão insuficiente"
        )


# 🟣 [RN1] - REGRAS DE NEGÓCIO E INTEGRIDADE DO CRUD
# ---------------------------------------------------------------

# - Todos os campos estruturais (Número de Série, Potência, Inversor, Modelo, Fornecedor) são de preenchimento obrigatório.
# - O Número de Série é a chave única da turbina eólica no sistema e não pode ser duplicado sob nenhuma hipótese.
# - A Potência Nominal deve ser informada em Watts e ter valor numérico estritamente maior que zero.
# - A Usina da turbina é herdada diretamente do Inversor selecionado para manter a integridade topológica do parque.
# - A cronologia de datas deve respeitar obrigatoriamente: Data de Compra <= Data de Instalação <= Data de Entrada em Operação.
# - Informar uma data de compra ou instalação exige informar o respectivo prazo de garantia contratual em meses (regra do par de campos).
# - A inativação de uma turbina não equivale à sua exclusão; a turbina inativa continua acessível para consultas e relatórios.
# - Turbinas associadas a ordens de serviço ativas ou histórico de manutenção não podem sofrer exclusão física.

if __name__ == "__main__":
    unittest.main()

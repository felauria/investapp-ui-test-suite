import base64
import os
import re

import pytest
import pytest_html
from playwright.sync_api import Page, expect

from pages.asset_manager_page import AssetManagerPage
from pages.login_modal_page import LoginModalPage
from pages.navbar_component import NavbarComponent
from pages.portfolio_page import PortfolioPage

UI_BASE_URL = os.getenv("UI_BASE_URL", "http://investapp-frontend.s3-website-us-east-1.amazonaws.com")
TEST_USER = os.getenv("TEST_USER", "userXX")
TEST_PASSWORD = os.getenv("TEST_PASSWORD", "password")


@pytest.fixture(scope="session")
def base_url():
    return UI_BASE_URL


@pytest.fixture
def navbar(page: Page) -> NavbarComponent:
    return NavbarComponent(page)


@pytest.fixture
def login_modal(page: Page) -> LoginModalPage:
    return LoginModalPage(page)


@pytest.fixture
def portfolio_page(page: Page) -> PortfolioPage:
    return PortfolioPage(page)


@pytest.fixture
def asset_manager_page(page: Page, base_url: str) -> AssetManagerPage:
    return AssetManagerPage(page, base_url)


@pytest.fixture
def logged_page(page: Page, base_url: str, navbar: NavbarComponent, login_modal: LoginModalPage) -> Page:
    """
    Fixture que entrega o navegador logado via POM.
    Abre o sistema, clica em Entrar na Navbar, executa o login e aguarda a sessão ativa.
    """
    page.goto(base_url)
    navbar.clicar_entrar()
    expect(login_modal.container_modal).to_be_visible()

    login_modal.realizar_login(TEST_USER, TEST_PASSWORD)
    expect(navbar.botao_sair).to_be_visible(timeout=10000)

    return page


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    extras = getattr(report, "extras", [])

    # Captura a tela ao final da execução do teste (com sucesso ou com erro)
    if report.when == "call":
        page = item.funcargs.get("page")
        if page and not page.is_closed():
            screenshot_dir = os.path.join("reports", "screenshots")
            os.makedirs(screenshot_dir, exist_ok=True)

            # O nome do teste vira nome de arquivo: troca o que não é seguro em caminhos
            nome_arquivo = re.sub(r"[^\w.-]+", "_", item.name).strip("_")
            screenshot_path = os.path.join(screenshot_dir, f"{nome_arquivo}.png")
            imagem = page.screenshot(path=screenshot_path, full_page=True)

            # Anexa a imagem ao relatório HTML quando ele foi pedido com --html
            if item.config.getoption("htmlpath", None):
                extras.append(pytest_html.extras.png(base64.b64encode(imagem).decode("ascii")))

    report.extras = extras

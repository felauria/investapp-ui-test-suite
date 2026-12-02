
import pytest
from playwright.sync_api import Page, expect

from pages.navbar_component import NavbarComponent
from pages.yield_simulator_page import YieldSimulatorPage


def test_simulador_inicia_com_12_meses(
    logged_page: Page,
    navbar: NavbarComponent
):
    """Verifica se o simulador inicia com 12 meses."""

    navbar.navegar_para_simulador()

    simulador = YieldSimulatorPage(logged_page)

    expect(simulador.input_meses).to_have_value("12")
    expect(simulador.botao_calcular).to_be_visible()


@pytest.mark.parametrize("meses", ["1", "12", "60"])
def test_calcular_evolucao_por_periodo(
    logged_page: Page,
    navbar: NavbarComponent,
    meses: str
):
    """Verifica projeções para diferentes períodos."""

    navbar.navegar_para_simulador()

    simulador = YieldSimulatorPage(logged_page)

    simulador.calcular_evolucao(meses)

    expect(simulador.linhas_projecao).to_have_count(
        int(meses),
        timeout=10000
    )


def test_exibir_resultado_consolidado(
    logged_page: Page,
    navbar: NavbarComponent
):
    """Verifica a apresentação do resultado consolidado."""

    navbar.navegar_para_simulador()

    simulador = YieldSimulatorPage(logged_page)

    simulador.calcular_evolucao("12")

    expect(simulador.tabela_projecao).to_be_visible()
    expect(simulador.tabela_consolidada).to_be_visible()


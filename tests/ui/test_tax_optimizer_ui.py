
import pytest
from playwright.sync_api import Page, expect

from pages.tax_optimizer_page import TaxOptimizerPage


def abrir_simulador_imposto(page: Page):
    """Acessa o Simulador de Imposto."""
    page.get_by_test_id("nav-tax-sim").click()


def test_campo_resgate_inicia_com_valor_padrao(
    logged_page: Page
):
    """Verifica o valor inicial do campo de resgate."""

    abrir_simulador_imposto(logged_page)

    simulador = TaxOptimizerPage(logged_page)

    expect(simulador.input_valor_resgate).to_have_value("1000")
    expect(simulador.botao_simular).to_be_visible()


@pytest.mark.parametrize("valor", ["500", "1000", "2000"])
def test_preencher_valor_para_resgate(
    logged_page: Page,
    valor: str
):
    """Verifica o preenchimento de diferentes valores."""

    abrir_simulador_imposto(logged_page)

    simulador = TaxOptimizerPage(logged_page)

    simulador.preencher_valor_resgate(valor)

    expect(simulador.input_valor_resgate).to_have_value(valor)


def test_simular_otimizacao_fiscal(
    logged_page: Page
):
    """Verifica se a simulação apresenta recomendações."""

    abrir_simulador_imposto(logged_page)

    simulador = TaxOptimizerPage(logged_page)

    simulador.preencher_valor_resgate("1000")
    simulador.simular_otimizacao()

    expect(simulador.tabela_recomendacoes).to_be_visible()
    expect(simulador.linhas_recomendacoes.first).to_be_visible()


def test_identificar_melhor_opcao_de_resgate(
    logged_page: Page
):
    """Verifica se o sistema identifica a melhor opção."""

    abrir_simulador_imposto(logged_page)

    simulador = TaxOptimizerPage(logged_page)

    simulador.preencher_valor_resgate("1000")
    simulador.simular_otimizacao()

    expect(simulador.melhor_opcao).to_be_visible()


def test_tabela_apresenta_recomendacoes(
    logged_page: Page
):
    """Verifica se a tabela apresenta as opções de resgate."""

    abrir_simulador_imposto(logged_page)

    simulador = TaxOptimizerPage(logged_page)

    simulador.simular_otimizacao()

    assert simulador.obter_quantidade_recomendacoes() > 0

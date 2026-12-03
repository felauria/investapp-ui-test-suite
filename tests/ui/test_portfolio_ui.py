
from playwright.sync_api import Page, expect

from pages.navbar_component import NavbarComponent
from pages.portfolio_page import PortfolioPage


def test_cadastrar_novo_aporte_carteira(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage
):
    """Valida a criação de aporte e sua exibição na carteira."""

    navbar.navegar_para_carteira()

    dias_inv = "0"
    dias_plan = "365"

    portfolio_page.cadastrar_aporte(
        ativo="Poupança",
        quantidade="2500.00",
        preco="1.00",
        dias_inv=dias_inv,
        dias_plan=dias_plan
    )

    linha_aporte = portfolio_page.obter_linha_por_ativo_e_prazo(
        "Poupança", dias_inv, dias_plan
    )

    expect(linha_aporte).to_be_visible(timeout=5000)
    expect(linha_aporte).to_contain_text("Poupança")


def test_remover_ativo_recalcula_patrimonio(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage
):
    """Valida a exclusão de ativo e a atualização do patrimônio."""

    navbar.navegar_para_carteira()

    # Cadastra um ativo para garantir que exista algo para excluir
    portfolio_page.cadastrar_aporte(
        ativo="Poupança",
        quantidade="2500.00",
        preco="1.00",
        dias_inv="0",
        dias_plan="365"
    )

    linha_ativo = portfolio_page.obter_linha_por_ativo_e_prazo(
        "Poupança", "0", "365"
    )

    expect(linha_ativo).to_be_visible(timeout=5000)

    # Guarda a quantidade de ativos antes da exclusão
    total_inicial = portfolio_page.total_de_ativos_listados()

    # Exclui especificamente o ativo cadastrado
    botao_excluir = linha_ativo.locator(
        "[data-testid^='btn-delete-asset-']"
    )
    botao_excluir.click()

    # Aguarda a atualização da aplicação
    logged_page.wait_for_timeout(2000)

    # Recarrega a página para conferir se a exclusão foi persistida
    logged_page.reload()
    navbar.navegar_para_carteira()

    linha_apos_exclusao = portfolio_page.obter_linha_por_ativo_e_prazo(
        "Poupança", "0", "365"
    )

    # Confirma que o ativo excluído não aparece mais
    expect(linha_apos_exclusao).to_have_count(0, timeout=10000)

    # Confirma que a quantidade de ativos diminuiu
    assert (
        portfolio_page.total_de_ativos_listados() < total_inicial
    ), "A quantidade de ativos não diminuiu após a exclusão."

    # Confirma que o patrimônio está sendo apresentado
    expect(portfolio_page.card_patrimonio_total).to_be_visible()

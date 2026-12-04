from decimal import Decimal, InvalidOperation

from playwright.sync_api import expect

from pages.asset_manager_page import AssetManagerPage
from pages.navbar_component import NavbarComponent


def test_tabela_publica_de_taxas_visivel(
    navbar: NavbarComponent,
    asset_manager_page: AssetManagerPage
):
    """Confirma que a tabela pública de taxas pode ser consultada sem login."""
    asset_manager_page.navegar()
    navbar.navegar_para_gerenciar_taxas()

    expect(asset_manager_page.tabela_taxas).to_be_visible()
    assert asset_manager_page.obter_quantidade_de_taxas() > 0


def test_alterar_taxa_anual_persiste_apos_recarregar(
    navbar: NavbarComponent,
    asset_manager_page: AssetManagerPage
):
    """Altera a taxa anual de um ativo e confere o valor após recarregar."""
    asset_manager_page.navegar()
    navbar.navegar_para_gerenciar_taxas()

    nome_ativo = asset_manager_page.obter_nome_do_ativo_editavel()
    valor_original = asset_manager_page.obter_valor_taxa(nome_ativo)
    try:
        taxa_original = Decimal(valor_original.replace(",", "."))
    except InvalidOperation as erro:
        raise AssertionError(f"Taxa anual inválida para {nome_ativo}: {valor_original!r}") from erro

    incremento = Decimal("0.01")
    nova_taxa = taxa_original + incremento if taxa_original < Decimal("99.99") else taxa_original - incremento
    valor_novo = format(nova_taxa, "f")

    asset_manager_page.alterar_taxa_anual(nome_ativo, valor_novo)
    try:
        expect(asset_manager_page.obter_campo_taxa(nome_ativo)).to_have_value(valor_novo)

        asset_manager_page.recarregar()
        navbar.navegar_para_gerenciar_taxas()
        expect(asset_manager_page.obter_campo_taxa(nome_ativo)).to_have_value(valor_novo)
    finally:
        # Restaura o dado compartilhado mesmo se a asserção de persistência falhar.
        asset_manager_page.recarregar()
        navbar.navegar_para_gerenciar_taxas()
        if asset_manager_page.obter_valor_taxa(nome_ativo) != valor_original:
            asset_manager_page.alterar_taxa_anual(nome_ativo, valor_original)
        expect(asset_manager_page.obter_campo_taxa(nome_ativo)).to_have_value(valor_original)

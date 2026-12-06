
import csv
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

from pages.navbar_component import NavbarComponent
from pages.portfolio_page import PortfolioPage


def carregar_dados_investimentos():
    """Carrega os dados de investimentos do arquivo CSV."""
    caminho = Path(__file__).parent / "data" / "investimentos.csv"

    with open(caminho, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


@pytest.mark.parametrize("dados", carregar_dados_investimentos())
def test_cadastrar_investimentos_ddt(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage,
    dados
):
    """Valida o cadastro de investimentos utilizando dados do CSV."""

    navbar.navegar_para_carteira()

    portfolio_page.cadastrar_aporte(
        ativo=dados["ativo"],
        quantidade=dados["quantidade"],
        preco=dados["preco"],
        dias_inv=dados["dias_inv"],
        dias_plan=dados["dias_plan"]
    )

    linha_aporte = portfolio_page.obter_linha_por_ativo_e_prazo(
        dados["ativo"],
        dados["dias_inv"],
        dados["dias_plan"]
    )

    expect(linha_aporte).to_be_visible(timeout=5000)
    expect(linha_aporte).to_contain_text(dados["ativo"])

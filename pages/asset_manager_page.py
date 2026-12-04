import re

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class AssetManagerPage(BasePage):
    """Page Object da tela pública de gerenciamento de taxas dos ativos."""

    def __init__(self, page: Page, base_url: str = ""):
        super().__init__(page, base_url)
        self.tabela_taxas = page.get_by_role("table").first
        self.linhas_taxas = self.tabela_taxas.locator("tbody tr")

    def obter_quantidade_de_taxas(self) -> int:
        """Retorna a quantidade de ativos listados na tabela de taxas."""
        self.tabela_taxas.wait_for(state="visible")
        return self.linhas_taxas.count()

    def obter_primeira_linha_editavel(self) -> Locator:
        """Retorna a primeira linha da tabela que contém uma taxa editável."""
        return self.linhas_taxas.filter(has=self.page.locator("input")).first

    def obter_nome_do_ativo_editavel(self) -> str:
        """Retorna o texto da primeira célula da primeira linha editável."""
        linha = self.obter_primeira_linha_editavel()
        linha.wait_for(state="visible")
        return linha.locator("td").first.inner_text().strip()

    def obter_campo_taxa(self, nome_ativo: str) -> Locator:
        """Localiza o campo da taxa anual na linha do ativo informado."""
        linha = self.linhas_taxas.filter(has_text=re.compile(re.escape(nome_ativo), re.I)).filter(
            has=self.page.locator("input")
        ).first
        return linha.locator("input").first

    def obter_valor_taxa(self, nome_ativo: str) -> str:
        """Lê o valor atual da taxa anual do ativo."""
        return self.obter_campo_taxa(nome_ativo).input_value()

    def alterar_taxa_anual(self, nome_ativo: str, percentual: str):
        """Altera a taxa anual e salva a linha correspondente."""
        linha = self.linhas_taxas.filter(has_text=re.compile(re.escape(nome_ativo), re.I)).filter(
            has=self.page.locator("input")
        ).first
        campo_taxa = linha.locator("input").first
        campo_taxa.fill(percentual)
        botao_salvar = linha.get_by_role("button", name=re.compile(r"salvar|atualizar", re.I)).first
        if botao_salvar.count() == 0:
            botao_salvar = self.page.get_by_role(
                "button", name=re.compile(r"salvar|atualizar", re.I)
            ).first
        botao_salvar.click()

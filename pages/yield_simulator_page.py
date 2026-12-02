
from playwright.sync_api import Page
from pages.base_page import BasePage


class YieldSimulatorPage(BasePage):
    """Representa a tela do Simulador de Rentabilidade."""

    def __init__(self, page: Page):
        super().__init__(page)

        # Campo e botão de cálculo
        self.input_meses = page.locator(
            "[data-testid='input-sim-months']"
        )

        self.botao_calcular = page.locator(
            "[data-testid='btn-calc-monthly']"
        )

        # Tabelas de resultados
        self.tabela_projecao = page.locator(
            "[data-testid='table-monthly-projection']"
        )

        self.tabela_consolidada = page.locator(
            "[data-testid='table-type-summary']"
        )

        self.linhas_projecao = self.tabela_projecao.locator(
            "tbody tr"
        )

    def obter_meses_selecionados(self) -> str:
        """Retorna a quantidade de meses informada."""
        return self.input_meses.input_value()

    def calcular_evolucao(self, meses: str):
        """Informa o período e calcula a evolução dos investimentos."""
        self.input_meses.fill(meses)
        self.botao_calcular.click()

    def obter_total_linhas_projecao(self) -> int:
        """Retorna a quantidade de meses apresentados na tabela."""
        return self.linhas_projecao.count()

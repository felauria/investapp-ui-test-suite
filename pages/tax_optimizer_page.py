
from playwright.sync_api import Page
from pages.base_page import BasePage


class TaxOptimizerPage(BasePage):
    """Representa a tela do Otimizador Fiscal de Resgate."""

    def __init__(self, page: Page):
        super().__init__(page)

        # Campo de valor para resgate
        self.input_valor_resgate = page.locator(
            "[data-testid='input-withdraw-amount']"
        )

        # Botão de simulação
        self.botao_simular = page.locator(
            "[data-testid='btn-calc-withdrawal']"
        )

        # Tabela de recomendações
        self.tabela_recomendacoes = page.locator(
            "[data-testid='table-tax-optimization']"
        )

        # Linhas das opções de resgate
        self.linhas_recomendacoes = (
            self.tabela_recomendacoes.locator("tbody tr")
        )

        # Melhor opção de resgate
        self.melhor_opcao = self.tabela_recomendacoes.get_by_text(
            "MELHOR OPÇÃO"
        )

    def obter_valor_resgate(self) -> str:
        """Retorna o valor informado para resgate."""
        return self.input_valor_resgate.input_value()

    def preencher_valor_resgate(self, valor: str):
        """Preenche o valor desejado para resgate."""
        self.input_valor_resgate.fill(valor)

    def simular_otimizacao(self):
        """Executa a simulação fiscal."""
        self.botao_simular.click()

    def obter_quantidade_recomendacoes(self) -> int:
        """Retorna a quantidade de opções apresentadas."""
        return self.linhas_recomendacoes.count()

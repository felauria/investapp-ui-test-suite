
from urllib.parse import urlsplit

from playwright.sync_api import Page, TimeoutError

from pages.portfolio_page import PortfolioPage


class ExceptionsAndA11yPage(PortfolioPage):
    """Encapsula testes negativos e de acessibilidade."""

    def __init__(self, page: Page):
        super().__init__(page)

        self.imagens = page.locator("img")
        self.imagens_sem_alt = page.locator("img:not([alt])")

        self.campos_desabilitados = page.locator(
            "input:disabled:visible, "
            "select:disabled:visible, "
            "textarea:disabled:visible"
        )

    def limpar_formulario(self):
        """Limpa os campos obrigatorios do formulario."""
        self.input_quantidade.fill("")
        self.input_preco_compra.fill("")
        self.input_dias_investidos.fill("")
        self.input_dias_planejados.fill("")

    def preencher_aporte_negativo(self):
        """Preenche um investimento com quantidade negativa."""
        opcao = self.select_ativo.locator(
            "option:not([disabled]):not([value=''])"
        ).first

        opcao.wait_for(state="attached")
        valor = opcao.evaluate("element => element.value")

        self.select_ativo.select_option(value=valor)
        self.input_quantidade.fill("-100")
        self.input_preco_compra.fill("1")
        self.input_dias_investidos.fill("30")
        self.input_dias_planejados.fill("365")

    def formulario_invalido(self):
        """Verifica a validacao nativa dos campos."""
        campos = [
            self.select_ativo,
            self.input_quantidade,
            self.input_preco_compra,
            self.input_dias_investidos,
            self.input_dias_planejados,
        ]

        return any(
            campo.evaluate("element => !element.validity.valid")
            for campo in campos
        )

    def bloquear_gravacoes(self):
        """Evita novas gravacoes na carteira compartilhada."""
        def interceptar(route):
            if route.request.method in (
                "POST", "PUT", "PATCH", "DELETE"
            ):
                route.abort()
            else:
                route.continue_()

        self.page.route("**/*", interceptar)

    def tentar_submeter(self):
        """Verifica se a interface tenta cadastrar o investimento."""
        if self.botao_adicionar.is_disabled():
            return False

        def requisicao_investimento(request):
            caminho = urlsplit(request.url).path.rstrip("/")
            return (
                request.method == "POST"
                and caminho.endswith("/api/investments")
            )

        clicou = False

        try:
            with self.page.expect_request(
                requisicao_investimento, timeout=5000
            ):
                self.botao_adicionar.click(timeout=5000)
                clicou = True

            return True

        except TimeoutError:
            if not clicou:
                raise

            return False

    def contar_imagens_sem_alt(self):
        """Conta imagens sem atributo alt."""
        return self.imagens_sem_alt.count()

    def verificar_campos_desabilitados(self):
        """Verifica se os campos bloqueiam a interacao."""
        campos = self.campos_desabilitados.all()
        falhas = 0

        for campo in campos:
            try:
                campo.click(trial=True, timeout=700)
                falhas += 1
            except TimeoutError:
                if campo.is_enabled():
                    falhas += 1

        return len(campos), falhas

    def telas_para_inspecao(self):
        """Percorre as telas para verificacoes de acessibilidade."""
        self.select_ativo.wait_for(state="visible")
        yield "Carteira"

        self.page.get_by_test_id("nav-yield-sim").click()
        self.page.get_by_test_id(
            "input-sim-months"
        ).wait_for(state="visible")
        yield "Simulador de Rentabilidade"

        self.page.get_by_test_id("nav-tax-sim").click()
        self.page.get_by_test_id(
            "input-withdraw-amount"
        ).wait_for(state="visible")
        yield "Otimizador Fiscal"

    def calcular_contraste(self):
        """Calcula o contraste basico do botao de adicionar."""
        self.botao_adicionar.wait_for(state="visible")

        return self.botao_adicionar.evaluate(r"""
            element => {
                const estilo = getComputedStyle(element);

                const rgb = cor =>
                    cor.match(/[\d.]+/g).map(Number);

                const texto = rgb(estilo.color);
                const fundo = rgb(estilo.backgroundColor);

                if (
                    estilo.backgroundImage !== "none" ||
                    (fundo.length === 4 && fundo[3] !== 1) ||
                    (texto.length === 4 && texto[3] !== 1)
                ) {
                    return null;
                }

                function luminancia(cor) {
                    const valores = cor.slice(0, 3).map(v => {
                        v = v / 255;
                        return v <= 0.04045
                            ? v / 12.92
                            : Math.pow((v + 0.055) / 1.055, 2.4);
                    });

                    return 0.2126 * valores[0]
                         + 0.7152 * valores[1]
                         + 0.0722 * valores[2];
                }

                const l1 = luminancia(texto);
                const l2 = luminancia(fundo);

                return (Math.max(l1, l2) + 0.05)
                     / (Math.min(l1, l2) + 0.05);
            }
        """)

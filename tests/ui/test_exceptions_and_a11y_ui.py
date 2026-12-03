
import os

import pytest
from playwright.sync_api import expect

from pages.exceptions_and_a11y_page import ExceptionsAndA11yPage


@pytest.fixture
def carteira_autenticada(request, navbar):
    usuario = os.getenv("TEST_USER", "")
    senha = os.getenv("TEST_PASSWORD", "")

    if (
        not usuario
        or usuario == "userXX"
        or not senha
        or senha == "password"
    ):
        pytest.skip("Credenciais de teste nao configuradas.")

    page = request.getfixturevalue("logged_page")
    navbar.navegar_para_carteira()

    carteira = ExceptionsAndA11yPage(page)
    expect(carteira.select_ativo).to_be_visible()

    return carteira


def verificar_rejeicao(carteira):
    """Confirma que a interface rejeita dados invalidos."""
    enviado = carteira.tentar_submeter()

    assert not enviado, (
        "A interface tentou cadastrar um investimento invalido."
    )

    if (
        carteira.formulario_invalido()
        or carteira.botao_adicionar.is_disabled()
    ):
        return

    expect(carteira.alerta_erro).to_be_visible()


def test_formulario_vazio(carteira_autenticada):
    """Valida a rejeicao de campos obrigatorios vazios."""
    carteira = carteira_autenticada

    carteira.bloquear_gravacoes()
    carteira.limpar_formulario()

    verificar_rejeicao(carteira)


def test_aporte_negativo(carteira_autenticada):
    """Valida a rejeicao de investimentos negativos."""
    carteira = carteira_autenticada

    carteira.bloquear_gravacoes()
    carteira.preencher_aporte_negativo()

    expect(carteira.input_quantidade).to_have_value("-100")

    verificar_rejeicao(carteira)


def test_campos_desabilitados(carteira_autenticada):
    """Verifica o bloqueio de interacao com campos desabilitados."""
    interface = carteira_autenticada
    total = 0

    for tela in interface.telas_para_inspecao():
        quantidade, falhas = (
            interface.verificar_campos_desabilitados()
        )

        total += quantidade

        print(f"{tela}: {quantidade} campos desabilitados.")

        assert falhas == 0, (
            f"Campos desabilitados permitem interacao em {tela}."
        )

    if total == 0:
        pytest.skip("Nenhum campo desabilitado encontrado.")


def test_acessibilidade_texto_alternativo(carteira_autenticada):
    """Verifica o atributo alt das imagens da interface."""
    interface = carteira_autenticada
    total = 0

    for tela in interface.telas_para_inspecao():
        quantidade = interface.imagens.count()
        total += quantidade

        print(f"{tela}: {quantidade} imagens encontradas.")

        assert interface.contar_imagens_sem_alt() == 0, (
            f"Imagens sem atributo alt encontradas em {tela}."
        )

    if total == 0:
        pytest.skip("Nenhuma imagem encontrada nas telas avaliadas.")


def test_acessibilidade_contraste(carteira_autenticada):
    """Verifica contraste minimo de 4.5:1 no botao."""
    interface = carteira_autenticada
    contraste = interface.calcular_contraste()

    if contraste is None:
        pytest.skip("Fundo nao suportado pela verificacao basica.")

    print(f"Contraste encontrado: {contraste:.2f}:1")

    assert contraste >= 4.5, (
        f"Contraste insuficiente: {contraste:.2f}:1."
    )

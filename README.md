# investapp-ui-test-suite

Testes de interface (UI) do InvestApp com Pytest e Playwright, no padrão Page Object Model (Laboratório 4).

## Como rodar

1. Crie o ambiente virtual e instale as dependências:

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   playwright install chromium
   ```

   No Codespaces, rode também `playwright install-deps`.

2. Copie o `.env.example` para `.env` e troque `userXX` e `password` pelos dados do grupo. O `.env` fica fora do GitHub.

3. Rode os testes:

   ```
   python -m pytest tests/ui -v -s
   ```

   Para ver o navegador abrindo: `python -m pytest tests/ui --headed --slowmo 300`.

   Para gerar o relatório HTML com as capturas de tela: `python -m pytest tests/ui --html=playwright-report.html --self-contained-html`.

Para depurar com F5, crie o `.vscode/launch.json` conforme o roteiro, usando `"envFile": "${workspaceFolder}/.env"` no lugar de usuário e senha escritos no arquivo. Ele fica fora do GitHub.

## Estrutura

- `pages/`: um Page Object por tela ou componente. Todo seletor fica aqui.
  - `base_page.py`: classe base com a instância de `Page`
  - `navbar_component.py`: barra superior (Entrar, Sair e links das abas)
  - `login_modal_page.py`: modal de login (US01)
  - `portfolio_page.py`: carteira de investimentos (US02)
  - `asset_manager_page.py`: gerenciamento público de taxas dos ativos (US05)
- `tests/ui/conftest.py`: fixtures dos Page Objects, `logged_page` (navegador já autenticado) e captura de tela ao fim de cada teste
- `tests/ui/test_auth_ui.py`: abertura e fechamento do modal, login com sucesso e credenciais inválidas
- `tests/ui/test_asset_manager_ui.py`: tabela pública, alteração de taxa anual e persistência após recarregar
- `tests/data/`: massa de dados em CSV para o teste DDT

## Regra do grupo

Os arquivos `test_*.py` não chamam `page.locator(...)`. Quem precisar de um elemento novo cria o localizador e o método de ação na classe em `pages/` e, se for uma página nova, adiciona a fixture dela no `conftest.py`.

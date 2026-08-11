# Google Login MVP

Aplicação Flask para validar login Google via OpenID Connect em um GitHub Codespace. O servidor entrega as páginas, arquivos estáticos, OAuth e API. As sessões ficam em arquivos no servidor; o SQLite contém exatamente as tabelas de negócio `usuarios` e `acessos`.

## Estrutura

```text
app/
  __init__.py        app factory e extensões
  auth.py            login, callback e logout
  api.py             APIs protegidas
  pages.py           páginas HTML
  models.py          usuarios e acessos
  session_guard.py   expiração por inatividade
  templates/         login.html e app.html
  static/css/        estilos
  static/js/         JavaScript
scripts/recreate_db.py
tests/
.devcontainer/devcontainer.json
run.py
```

## Execução local

Requer Python 3.12.

```bash
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env       # Windows: Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Preencha `.env` com `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` e a saída do último comando em `FLASK_SECRET_KEY`. Opcionalmente use `APP_BASE_URL` e `DATABASE_URL`. Inicie com:

```bash
python run.py
```

O servidor escuta em `0.0.0.0:3000`. Sem os três segredos obrigatórios, a inicialização falha com uma mensagem clara.

## Google Auth Platform e Codespaces

1. No GitHub, abra o repositório, escolha **Code > Codespaces > Create codespace**. O container instala as dependências, mas não inicia o servidor.
2. Descubra a base pela aba **PORTS** ou construa `https://<CODESPACE_NAME>-3000.<GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN>`. No domínio padrão, ela se parece com `https://<codespace>-3000.app.github.dev`.
3. No Google Cloud Console, abra **Google Auth Platform**. Configure **Branding**, defina **Audience** como **External**, mantenha **Testing** e adicione as contas de teste exigidas pelo Google.
4. Use apenas os escopos básicos `openid`, `email` e `profile`.
5. Em **Clients**, crie um cliente **Web application**. Cadastre exatamente `https://<codespace>-3000.app.github.dev/auth/callback` em **Authorized redirect URIs**, substituindo `<codespace>`. Não use curingas.
6. Em **Settings > Secrets and variables > Codespaces**, crie `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` e `FLASK_SECRET_KEY`. Segredos adicionados depois da criação exigem reiniciar ou reconstruir o Codespace.
7. Execute `python run.py` e, na aba **PORTS**, altere a visibilidade da porta 3000 para **Public**. Alternativamente: `gh codespace ports visibility 3000:public -c "$CODESPACE_NAME"`.

O callback usa `APP_BASE_URL` quando definido; caso contrário, calcula automaticamente a URL com as variáveis do Codespaces. Fora do Codespaces, deriva a URL da requisição.

## Banco e sessões

No primeiro login, o usuário é inserido. Nos seguintes, nome e e-mail são atualizados sem alterar `primeiro_acesso`; cada login cria um novo `acessos`. A sessão não é persistente no navegador e expira após cinco minutos sem uma requisição autenticada válida.

Recrie o banco com confirmação:

```bash
python scripts/recreate_db.py
# ou, sem pergunta:
python scripts/recreate_db.py --yes
```

## Testes

Os testes usam SQLite temporário, relógio controlado e cliente Authlib simulado; não acessam o Google.

```bash
pytest
pytest --cov=app --cov-report=term-missing
```

## Solução de problemas

- `redirect_uri_mismatch`: copie da aba PORTS a URL correta e cadastre a URI completa terminada em `/auth/callback`; confira protocolo, nome e porta. Não use curinga.
- `access_denied`: confirme Audience External, modo Testing e inclua a conta em Test users, se o Google exigir.
- Segredos ausentes: confira os três Codespaces Secrets e reinicie/reconstrua o Codespace.
- Porta não encaminhada: inicie `python run.py`, abra PORTS, encaminhe 3000 e torne-a pública.
- Banco ausente: a aplicação o cria ao iniciar; confira permissão de escrita em `instance/` ou rode o script de recriação.

## Limitações do MVP

A porta pública pode ser acessada por qualquer pessoa que conheça a URL, e qualquer conta Google capaz de concluir o fluxo é aceita — não há allowlist ou restrição de domínio. O logout encerra somente esta aplicação, sem desconectar ou revogar a conta Google. O SQLite e as sessões são locais ao Codespace e serão perdidos se ele for excluído.

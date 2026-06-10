# Claude Vertex — Ambiente de Desenvolvimento

Projeto Python para uso da API da Anthropic via OpenRouter com ambiente virtual gerenciado pelo **uv**.

---

## Pré-requisitos

- [uv](https://docs.astral.sh/uv/getting-started/installation/) instalado
- Python 3.11+
- Conta no [OpenRouter](https://openrouter.ai/) com uma API key

---

## Comandos executados para criar este projeto

### 1. Inicializar o projeto com uv

```bash
uv init --python 3.11 .
```

Cria o `pyproject.toml`, o ambiente virtual em `.venv/` e o arquivo `main.py` de exemplo.

### 2. Instalar as dependências principais

```bash
uv add openai python-dotenv
```

Instala o cliente compatível com OpenRouter e o carregamento de `.env`:

| Pacote | Versão |
|---|---|
| openai | 2.41.0 |
| python-dotenv | 1.2.2 |

---

## Ativar o ambiente virtual

**PowerShell:**
```powershell
.venv\Scripts\Activate.ps1
```

**Git Bash / MSYS2:**
```bash
source .venv/Scripts/activate
```

**CMD:**
```cmd
.venv\Scripts\activate.bat
```

---

## Configurar a chave de API

Crie um arquivo `.env` na raiz do projeto:

```env
OPENROUTER_API_KEY=sua-chave-aqui
OPENROUTER_MODEL=anthropic/claude-3-haiku
```

Ou exporte como variável de ambiente:

```bash
export OPENROUTER_API_KEY="sua-chave-aqui"   # Linux/Mac/Git Bash
$env:OPENROUTER_API_KEY="sua-chave-aqui"     # PowerShell
```

---

## Adicionar mais dependências (quando necessário)

```bash
uv add python-dotenv   # carregar .env automaticamente
uv add pandas          # análise de dados
uv add streamlit       # interface web
```

---

## Rodar um script

```bash
uv run main.py
```

Ou com o ambiente ativo:

```bash
python main.py
```

Para enviar um prompt direto pela linha de comando:

```bash
uv run main.py "Resuma em uma frase o que este projeto faz."
```

# Arquitetura padrão FastAPI (deste projeto)

Estrutura de pastas adotada para APIs FastAPI, seguindo a skill `fastapi-dev`
(plugin `fastapi-toolkit`).

```
app/
├── main.py            # cria o FastAPI() e inclui os routers
├── routers/
│   └── items.py       # APIRouter com os endpoints (CRUD) do recurso
├── schemas/
│   └── items.py        # modelos Pydantic de entrada/saída (Create/Update/Out)
└── services/
    └── items.py        # lógica de negócio / acesso a dados, separada do router

tests/
└── test_items.py       # testes com TestClient (skill fastapi-unit-tester)
```

## Convenções

- **Routers** (`app/routers/<recurso>.py`): só orquestram request → service →
  response. Sem lógica de negócio nem acesso a dados direto.
- **Schemas** (`app/schemas/<recurso>.py`): um schema por finalidade —
  `<Recurso>Create`, `<Recurso>Update`, `<Recurso>Out`. Nunca reaproveitar o
  schema de saída como entrada (evita vazar campos como `id` na criação).
- **Services** (`app/services/<recurso>.py`): funções puras de
  negócio/persistência. Hoje usa um dicionário em memória — trocar por banco
  de dados aqui não deve mudar o router.
- **Status codes**: usar `status.HTTP_*` do FastAPI; `404` para não encontrado,
  `422` (automático do Pydantic) para payload inválido, `201`/`204` para
  criação/remoção.

## Exemplo implementado

CRUD de `items` (`/items`):

| Método | Rota | Descrição |
|---|---|---|
| GET | `/items/` | lista todos |
| GET | `/items/{id}` | busca por id (404 se não existir) |
| POST | `/items/` | cria (201) |
| PUT | `/items/{id}` | atualiza (404 se não existir) |
| DELETE | `/items/{id}` | remove (204, 404 se não existir) |

## Rodar localmente

```bash
uv run uvicorn app.main:app --reload
```

## Rodar os testes

```bash
uv run pytest -v
```

## Adicionar um novo recurso

1. Criar `app/schemas/<recurso>.py` com `Create`/`Update`/`Out`
2. Criar `app/services/<recurso>.py` com a lógica (CRUD)
3. Criar `app/routers/<recurso>.py` com o `APIRouter` e os endpoints
4. Registrar o router em `app/main.py` (`app.include_router(...)`)
5. Criar `tests/test_<recurso>.py` cobrindo caminho feliz, 404, 422

---

## Módulo OpenRouter (`/openrouter`)

Integração com a [API do OpenRouter](https://openrouter.ai/) para consultar
modelos disponíveis e usar modelos multimodais (texto, imagem, vídeo).

- `app/services/openrouter_client.py` — client HTTP (via `httpx`) que busca
  `/models` (com cache de 5 min), monta `ModelInfo`/`ModelPricing` e expõe
  helpers de filtro: `list_free_models`, `list_models_by_output_modality`,
  `list_models_by_input_modality`, `cheapest`
- `app/schemas/openrouter.py` — schemas Pydantic de request/response
- `app/routers/openrouter.py` — endpoints

### Endpoints

| Método | Rota | Descrição |
|---|---|---|
| GET | `/openrouter/models/free` | lista modelos gratuitos (pricing zerado) |
| GET | `/openrouter/models/image-generation` | modelos com `output_modalities` contendo `image` |
| GET | `/openrouter/models/video-generation` | modelos com `output_modalities` contendo `video` |
| GET | `/openrouter/models/cheapest?modality=` | modelo mais barato (geral, ou filtrado por modalidade de saída) |
| POST | `/openrouter/image-to-text` | upload de imagem (PNG/JPEG/WEBP/GIF, até 5MB) + prompt → descrição em texto |
| POST | `/openrouter/text-to-image` | prompt → imagem (base64 ou URL) |
| POST | `/openrouter/text-to-video` | prompt → vídeo (URL), se houver modelo disponível |

### Regra de seleção de modelo

Os endpoints `image-to-text`, `text-to-image` e `text-to-video` **sempre
escolhem o modelo mais barato** (`cheapest`) entre os modelos compatíveis com
a modalidade necessária — nunca um modelo fixo no código.

> ⚠️ Nem todo provedor disponibiliza modelos de geração de imagem/vídeo via
> OpenRouter no momento. Se nenhum modelo compatível for encontrado, os
> endpoints retornam `503 Service Unavailable`.

### Configuração

Requer `OPENROUTER_API_KEY` definido em `.env` (já usado pelo `main.py`).

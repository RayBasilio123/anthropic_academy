---
name: fastapi-dev
description: Cria e organiza endpoints, routers e schemas Pydantic em projetos FastAPI seguindo boas práticas de estrutura. Use quando o usuário pedir para criar um endpoint, uma rota, um router, um schema/modelo Pydantic, ou estruturar um projeto FastAPI.
---

# FastAPI Dev

Ajuda a criar e organizar código de uma API FastAPI seguindo uma estrutura
padrão de projeto.

## Instruções

### 1. Estrutura de pastas recomendada

```
app/
├── main.py            # cria a instância FastAPI e inclui os routers
├── routers/
│   └── <recurso>.py   # APIRouter com os endpoints do recurso
├── schemas/
│   └── <recurso>.py   # modelos Pydantic (request/response)
├── models/
│   └── <recurso>.py   # modelos de dados/ORM (se houver banco)
├── services/
│   └── <recurso>.py   # lógica de negócio, separada dos endpoints
└── dependencies.py    # dependências reutilizáveis (auth, db session, etc.)
```

Se o projeto já tiver uma estrutura diferente, **seguir a estrutura existente**
em vez de impor essa.

### 2. Schemas Pydantic

- Um schema de **entrada** (request) e um de **saída** (response) por recurso,
  mesmo que pareçam iguais no início — evita vazar campos internos depois
- Usar `BaseModel` do Pydantic v2 (`pydantic`)

```python
from pydantic import BaseModel


class ItemCreate(BaseModel):
    name: str
    price: float


class ItemOut(BaseModel):
    id: int
    name: str
    price: float

    model_config = {"from_attributes": True}
```

### 3. Routers e endpoints

```python
from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/items", tags=["items"])


@router.get("/{item_id}", response_model=ItemOut)
def get_item(item_id: int):
    item = find_item(item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item não encontrado")
    return item


@router.post("/", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate):
    return save_item(payload)
```

- Sempre declarar `response_model`
- Usar `status` do FastAPI em vez de números mágicos
- Erros de negócio → `HTTPException` com status code apropriado (`404`, `409`, `422`, etc.)
- Lógica de negócio (acesso a dados, regras) fica em `services/`, não no
  corpo do endpoint

### 4. Registrar o router em `main.py`

```python
from fastapi import FastAPI
from app.routers import items

app = FastAPI()
app.include_router(items.router)
```

### 5. Após criar/alterar endpoints

- Sugerir (ou usar a skill `fastapi-unit-tester`) a criação de testes para os
  novos endpoints
- Rodar `uv run uvicorn app.main:app --reload` para verificar manualmente, se
  o usuário pedir

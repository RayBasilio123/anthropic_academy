---
name: fastapi-unit-tester
description: Escreve e roda testes unitários para endpoints FastAPI usando pytest e TestClient/httpx. Use quando o usuário pedir para testar, criar testes, ou escrever testes unitários para uma API/rota/endpoint FastAPI.
---

# FastAPI Unit Tester

Cria testes unitários para endpoints FastAPI seguindo o padrão `pytest` +
`fastapi.testclient.TestClient` (ou `httpx.AsyncClient` para endpoints async).

## Instruções

### 1. Levantar o contexto

- Localizar o app FastAPI (`FastAPI()`) e os routers/endpoints relevantes
- Verificar se já existe `tests/` e `conftest.py` no projeto — reutilizar
  fixtures existentes (ex.: client, sessão de banco, overrides de dependência)
- Verificar se `pytest`, `httpx` e (se necessário) `pytest-asyncio` estão nas
  dependências do projeto

### 2. Estrutura do teste

Para endpoints síncronos:

```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_get_item_returns_200():
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "Item 1"}
```

Para endpoints assíncronos (com `pytest-asyncio`):

```python
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_get_item_returns_200():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/items/1")
    assert response.status_code == 200
```

### 3. O que cobrir

- **Caminho feliz**: status code e formato/conteúdo da resposta
- **Validação de entrada**: payloads inválidos devem retornar `422`
- **Casos de erro**: recursos inexistentes (`404`), permissões (`401`/`403`)
- **Dependências**: usar `app.dependency_overrides` para mockar autenticação,
  banco de dados, serviços externos — nunca chamar serviços reais nos testes

```python
def override_get_db():
    yield FakeSession()


app.dependency_overrides[get_db] = override_get_db
```

### 4. Convenções

- Um arquivo de teste por router/módulo: `tests/test_<modulo>.py`
- Nomes de teste descritivos: `test_<ação>_<condição>_<resultado_esperado>`
- Usar fixtures do `conftest.py` para o `client` e para dados de setup
- Limpar `app.dependency_overrides` após o teste (fixture com `yield` + cleanup)

### 5. Rodar os testes

```bash
uv run pytest -v
uv run pytest tests/test_<modulo>.py -v
```

Se algum teste falhar, ler o traceback, ajustar o teste ou apontar a causa no
código antes de seguir para o próximo endpoint.

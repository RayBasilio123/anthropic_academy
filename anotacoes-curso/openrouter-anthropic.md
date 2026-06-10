# API da Anthropic via OpenRouter

## Setup do projeto

- Gerenciador de pacotes/ambiente: **uv**
- Dependências: `openai` (cliente compatível com OpenRouter) + `python-dotenv`
- Chave de API fica em `.env` (nunca commitar esse arquivo — está no `.gitignore`)

## Modelos Claude disponíveis via OpenRouter

| Modelo | Uso |
|---|---|
| `anthropic/claude-haiku-4-5` | mais barato e rápido |
| `anthropic/claude-sonnet-4-5` | equilibrado |
| `anthropic/claude-opus-4` | mais capaz |

> `anthropic/claude-3-haiku` está descontinuado — usar `claude-haiku-4-5` no lugar.

## Diferenças: Anthropic SDK direto vs OpenRouter + OpenAI SDK

| | Anthropic SDK direto | OpenRouter + OpenAI SDK |
|---|---|---|
| Cliente | `anthropic.Anthropic()` | `OpenAI(base_url=openrouter)` |
| Chamada simples | `client.messages.create(...)` | `client.chat.completions.create(...)` |
| Streaming | `client.messages.stream()` + `stream.text_stream` | `create(stream=True)` + `chunk.choices[0].delta.content` |
| Custo | Pago (com free tier) | Grátis (com limitações) |

## Conversas com contexto

O Claude **não guarda histórico** entre chamadas — é preciso manter a lista de
`messages` no código e reenviar tudo a cada chamada.

Fluxo:
1. Adicionar mensagem do usuário (`role: "user"`)
2. Chamar o modelo e guardar a resposta como `role: "assistant"`
3. Adicionar a próxima pergunta do usuário
4. Reenviar a lista completa de mensagens

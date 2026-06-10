import os
import sys

from dotenv import load_dotenv
from openai import OpenAI


# Modelos Claude disponíveis via OpenRouter:
# "anthropic/claude-haiku-4-5"   — mais barato e rápido
# "anthropic/claude-sonnet-4-5"  — equilibrado
# "anthropic/claude-opus-4"      — mais capaz
DEFAULT_MODEL = os.getenv("OPENROUTER_MODEL", "anthropic/claude-haiku-4-5")


def main():
    load_dotenv()

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Defina OPENROUTER_API_KEY no ambiente ou no arquivo .env.")

    client = OpenAI(
        api_key=api_key,
        base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
    )

    prompt = " ".join(sys.argv[1:]).strip() or "Explique em uma frase por que este modelo foi escolhido."

    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        max_tokens=1000,
        messages=[
            {"role": "system", "content": "Você é um assistente direto e objetivo."},
            {"role": "user", "content": prompt},
        ],
    )

    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()

import os
import sys

from dotenv import load_dotenv
from openai import OpenAI


DEFAULT_MODEL = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3-haiku")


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
        messages=[
            {"role": "system", "content": "Você é um assistente direto e objetivo."},
            {"role": "user", "content": prompt},
        ],
    )

    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()

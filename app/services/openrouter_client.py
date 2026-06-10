import base64
import os
import time

import httpx
from dotenv import load_dotenv

from app.schemas.openrouter import ModelInfo, ModelPricing

load_dotenv()

OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

_CACHE_TTL_SECONDS = 300
_models_cache: dict = {"data": None, "fetched_at": 0.0}


def _headers() -> dict:
    if not OPENROUTER_API_KEY:
        raise RuntimeError("Defina OPENROUTER_API_KEY no ambiente ou no arquivo .env.")
    return {"Authorization": f"Bearer {OPENROUTER_API_KEY}"}


def _fetch_raw_models() -> list[dict]:
    now = time.time()
    cached = _models_cache["data"]
    if cached is not None and now - _models_cache["fetched_at"] < _CACHE_TTL_SECONDS:
        return cached

    response = httpx.get(f"{OPENROUTER_BASE_URL}/models", headers=_headers(), timeout=30)
    response.raise_for_status()
    data = response.json()["data"]
    _models_cache["data"] = data
    _models_cache["fetched_at"] = now
    return data


def _to_model_info(raw: dict) -> ModelInfo:
    pricing_raw = raw.get("pricing") or {}

    def _price(key: str) -> float:
        try:
            return float(pricing_raw.get(key, 0) or 0)
        except (TypeError, ValueError):
            return 0.0

    pricing = ModelPricing(
        prompt=_price("prompt"),
        completion=_price("completion"),
        image=_price("image") if "image" in pricing_raw else None,
        request=_price("request") if "request" in pricing_raw else None,
    )
    architecture = raw.get("architecture") or {}
    return ModelInfo(
        id=raw["id"],
        name=raw.get("name", raw["id"]),
        pricing=pricing,
        context_length=raw.get("context_length"),
        input_modalities=architecture.get("input_modalities") or [],
        output_modalities=architecture.get("output_modalities") or [],
        is_free=pricing.prompt == 0.0 and pricing.completion == 0.0,
    )


def list_models() -> list[ModelInfo]:
    return [_to_model_info(raw) for raw in _fetch_raw_models()]


def list_free_models() -> list[ModelInfo]:
    return [m for m in list_models() if m.is_free]


def list_models_by_output_modality(modality: str) -> list[ModelInfo]:
    return [m for m in list_models() if modality in m.output_modalities]


def list_models_by_input_modality(modality: str) -> list[ModelInfo]:
    return [m for m in list_models() if modality in m.input_modalities]


def cheapest(models: list[ModelInfo]) -> ModelInfo | None:
    if not models:
        return None
    return min(models, key=lambda m: m.pricing.prompt + m.pricing.completion)


def chat_completion(
    model: str,
    messages: list[dict],
    modalities: list[str] | None = None,
    max_tokens: int = 1000,
) -> dict:
    payload: dict = {"model": model, "messages": messages, "max_tokens": max_tokens}
    if modalities:
        payload["modalities"] = modalities

    response = httpx.post(
        f"{OPENROUTER_BASE_URL}/chat/completions",
        headers={**_headers(), "Content-Type": "application/json"},
        json=payload,
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def encode_image_to_data_url(content: bytes, content_type: str) -> str:
    encoded = base64.b64encode(content).decode("utf-8")
    return f"data:{content_type};base64,{encoded}"

import io

from fastapi.testclient import TestClient

from app.main import app
from app.schemas.openrouter import ModelInfo, ModelPricing
from app.services import openrouter_client

client_app = TestClient(app)


FREE_MODEL = ModelInfo(
    id="meta/llama-free",
    name="Llama Free",
    pricing=ModelPricing(prompt=0.0, completion=0.0),
    is_free=True,
    input_modalities=["text"],
    output_modalities=["text"],
)

PAID_MODEL = ModelInfo(
    id="openai/gpt-paid",
    name="GPT Paid",
    pricing=ModelPricing(prompt=0.000005, completion=0.000015),
    input_modalities=["text"],
    output_modalities=["text"],
)

VISION_MODEL = ModelInfo(
    id="vision/cheap",
    name="Vision Cheap",
    pricing=ModelPricing(prompt=0.0000001, completion=0.0000002),
    input_modalities=["text", "image"],
    output_modalities=["text"],
)

IMAGE_GEN_MODEL = ModelInfo(
    id="image-gen/cheap",
    name="Image Gen Cheap",
    pricing=ModelPricing(prompt=0.0000001, completion=0.0000002, image=0.001),
    input_modalities=["text"],
    output_modalities=["text", "image"],
)


def test_get_free_models(monkeypatch):
    monkeypatch.setattr(openrouter_client, "list_free_models", lambda: [FREE_MODEL])

    response = client_app.get("/openrouter/models/free")

    assert response.status_code == 200
    assert response.json() == [FREE_MODEL.model_dump()]


def test_get_video_generation_models_empty(monkeypatch):
    monkeypatch.setattr(openrouter_client, "list_models_by_output_modality", lambda modality: [])

    response = client_app.get("/openrouter/models/video-generation")

    assert response.status_code == 200
    assert response.json() == []


def test_get_cheapest_model_overall(monkeypatch):
    monkeypatch.setattr(openrouter_client, "list_models", lambda: [PAID_MODEL, FREE_MODEL])

    response = client_app.get("/openrouter/models/cheapest")

    assert response.status_code == 200
    assert response.json()["id"] == "meta/llama-free"


def test_get_cheapest_model_no_match(monkeypatch):
    monkeypatch.setattr(openrouter_client, "list_models_by_output_modality", lambda modality: [])

    response = client_app.get("/openrouter/models/cheapest", params={"modality": "video"})

    assert response.status_code == 404


def test_image_to_text(monkeypatch):
    monkeypatch.setattr(openrouter_client, "list_models_by_input_modality", lambda modality: [VISION_MODEL])
    monkeypatch.setattr(openrouter_client, "encode_image_to_data_url", lambda content, ct: "data:image/png;base64,xxx")
    monkeypatch.setattr(
        openrouter_client,
        "chat_completion",
        lambda **kwargs: {"choices": [{"message": {"content": "Uma imagem de teste"}}]},
    )

    response = client_app.post(
        "/openrouter/image-to-text",
        files={"file": ("test.png", io.BytesIO(b"fake-image-bytes"), "image/png")},
        data={"prompt": "Descreva"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["model"] == "vision/cheap"
    assert body["description"] == "Uma imagem de teste"


def test_image_to_text_invalid_type():
    response = client_app.post(
        "/openrouter/image-to-text",
        files={"file": ("test.txt", io.BytesIO(b"abc"), "text/plain")},
    )

    assert response.status_code == 415


def test_image_to_text_too_large(monkeypatch):
    monkeypatch.setattr(openrouter_client, "list_models_by_input_modality", lambda modality: [VISION_MODEL])

    big_content = b"x" * (5 * 1024 * 1024 + 1)
    response = client_app.post(
        "/openrouter/image-to-text",
        files={"file": ("test.png", io.BytesIO(big_content), "image/png")},
    )

    assert response.status_code == 413


def test_text_to_image(monkeypatch):
    monkeypatch.setattr(openrouter_client, "list_models_by_output_modality", lambda modality: [IMAGE_GEN_MODEL])
    monkeypatch.setattr(
        openrouter_client,
        "chat_completion",
        lambda **kwargs: {
            "choices": [
                {"message": {"images": [{"image_url": {"url": "data:image/png;base64,abc123"}}]}}
            ]
        },
    )

    response = client_app.post("/openrouter/text-to-image", json={"prompt": "Um gato astronauta"})

    assert response.status_code == 200
    body = response.json()
    assert body["model"] == "image-gen/cheap"
    assert body["image_base64"] == "abc123"
    assert body["mime_type"] == "image/png"


def test_text_to_image_no_models(monkeypatch):
    monkeypatch.setattr(openrouter_client, "list_models_by_output_modality", lambda modality: [])

    response = client_app.post("/openrouter/text-to-image", json={"prompt": "Um gato astronauta"})

    assert response.status_code == 503


def test_text_to_image_invalid_payload():
    response = client_app.post("/openrouter/text-to-image", json={})

    assert response.status_code == 422


def test_text_to_video_no_models(monkeypatch):
    monkeypatch.setattr(openrouter_client, "list_models_by_output_modality", lambda modality: [])

    response = client_app.post("/openrouter/text-to-video", json={"prompt": "Um gato voando"})

    assert response.status_code == 503

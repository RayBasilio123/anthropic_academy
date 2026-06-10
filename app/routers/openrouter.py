from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.schemas.openrouter import (
    ImageToTextResponse,
    ModelInfo,
    TextPromptRequest,
    TextToImageResponse,
    TextToVideoResponse,
)
from app.services import openrouter_client as client

router = APIRouter(prefix="/openrouter", tags=["openrouter"])

ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp", "image/gif"}
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


@router.get("/models/free", response_model=list[ModelInfo])
def get_free_models():
    """Lista os modelos gratuitos (pricing zerado) disponíveis no OpenRouter."""
    return client.list_free_models()


@router.get("/models/image-generation", response_model=list[ModelInfo])
def get_image_generation_models():
    """Lista modelos com suporte a geração de imagem (output_modalities contém 'image')."""
    return client.list_models_by_output_modality("image")


@router.get("/models/video-generation", response_model=list[ModelInfo])
def get_video_generation_models():
    """Lista modelos com suporte a geração de vídeo (output_modalities contém 'video')."""
    return client.list_models_by_output_modality("video")


@router.get("/models/cheapest", response_model=ModelInfo)
def get_cheapest_model(modality: str | None = None):
    """
    Retorna o modelo mais barato (soma de pricing.prompt + pricing.completion).

    Se `modality` for informado, filtra antes pelos modelos cujo
    `output_modalities` contém esse valor (ex: `image`, `video`, `text`).
    """
    models = client.list_models_by_output_modality(modality) if modality else client.list_models()
    model = client.cheapest(models)
    if model is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nenhum modelo encontrado para esse filtro")
    return model


@router.post("/image-to-text", response_model=ImageToTextResponse)
async def image_to_text(
    file: UploadFile = File(..., description="Imagem em PNG, JPEG, WEBP ou GIF, até 5MB"),
    prompt: str = Form("Descreva esta imagem em detalhes.", description="Instrução para a descrição da imagem"),
):
    """Recebe uma imagem e retorna sua descrição em texto, usando o modelo de visão mais barato disponível."""
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Tipo de arquivo não suportado: {file.content_type}. Use PNG, JPEG, WEBP ou GIF.",
        )

    content = await file.read()
    if len(content) > MAX_IMAGE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Imagem maior que 5MB.",
        )

    model = client.cheapest(client.list_models_by_input_modality("image"))
    if model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Nenhum modelo com suporte a entrada de imagem disponível no momento",
        )

    data_url = client.encode_image_to_data_url(content, file.content_type)
    response = client.chat_completion(
        model=model.id,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            }
        ],
    )
    description = response["choices"][0]["message"]["content"] or ""
    return ImageToTextResponse(model=model.id, description=description)


@router.post("/text-to-image", response_model=TextToImageResponse)
def text_to_image(payload: TextPromptRequest):
    """Gera uma imagem a partir de um texto, usando o modelo de geração de imagem mais barato disponível."""
    model = client.cheapest(client.list_models_by_output_modality("image"))
    if model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Nenhum modelo de geração de imagem disponível no momento",
        )

    response = client.chat_completion(
        model=model.id,
        messages=[{"role": "user", "content": payload.prompt}],
        modalities=["image", "text"],
    )
    message = response["choices"][0]["message"]
    images = message.get("images") or []
    if not images:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="O modelo não retornou nenhuma imagem")

    image_url = images[0]["image_url"]["url"]
    if image_url.startswith("data:"):
        header, b64data = image_url.split(",", 1)
        mime_type = header.removeprefix("data:").split(";")[0]
        return TextToImageResponse(model=model.id, image_base64=b64data, mime_type=mime_type)

    return TextToImageResponse(model=model.id, image_url=image_url)


@router.post("/text-to-video", response_model=TextToVideoResponse)
def text_to_video(payload: TextPromptRequest):
    """Gera um vídeo a partir de um texto, usando o modelo de geração de vídeo mais barato disponível."""
    model = client.cheapest(client.list_models_by_output_modality("video"))
    if model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Nenhum modelo de geração de vídeo disponível no momento via OpenRouter",
        )

    response = client.chat_completion(
        model=model.id,
        messages=[{"role": "user", "content": payload.prompt}],
        modalities=["video", "text"],
    )
    message = response["choices"][0]["message"]
    videos = message.get("videos") or []
    video_url = videos[0]["video_url"]["url"] if videos else None
    return TextToVideoResponse(model=model.id, video_url=video_url, status="completed" if video_url else "no_output")

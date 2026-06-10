from pydantic import BaseModel, Field


class ModelPricing(BaseModel):
    prompt: float = 0.0
    completion: float = 0.0
    image: float | None = None
    request: float | None = None


class ModelInfo(BaseModel):
    id: str
    name: str
    pricing: ModelPricing
    context_length: int | None = None
    input_modalities: list[str] = Field(default_factory=list)
    output_modalities: list[str] = Field(default_factory=list)
    is_free: bool = False


class TextPromptRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4000, description="Texto de entrada (prompt)")


class ImageToTextResponse(BaseModel):
    model: str
    description: str


class TextToImageResponse(BaseModel):
    model: str
    image_base64: str | None = None
    image_url: str | None = None
    mime_type: str | None = None


class TextToVideoResponse(BaseModel):
    model: str
    video_url: str | None = None
    status: str

from pydantic import BaseModel, Field


class GatewayGenerationResponse(BaseModel):
    provider: str = Field(default="flux-schnell-local")
    mime_type: str = Field(default="image/png")
    image_base64: str
    detail: str | None = None
    prompt_id: str | None = None

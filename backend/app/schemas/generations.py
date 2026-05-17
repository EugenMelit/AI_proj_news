from pydantic import BaseModel, Field


class GenerationResponse(BaseModel):
    generation_id: str = Field(..., description="Unique generation request identifier")
    status: str = Field(..., description="Current generation status")
    prompt: str
    source_filename: str
    provider: str
    result_image_url: str | None = None
    result_image_data_url: str | None = None
    detail: str | None = None

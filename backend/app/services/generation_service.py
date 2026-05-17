from uuid import uuid4

from fastapi import UploadFile

from app.core.config import settings
from app.integrations.flux_local import FluxLocalClient
from app.schemas.generations import GenerationResponse

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


class GenerationService:
    def __init__(self) -> None:
        self.flux_client = FluxLocalClient(
            base_url=settings.flux_api_url,
            timeout_seconds=settings.flux_request_timeout_seconds,
        )

    async def create_generation(
        self,
        *,
        prompt: str,
        image: UploadFile,
        pose_image: UploadFile | None = None,
    ) -> GenerationResponse:
        normalized_prompt = prompt.strip()
        if not normalized_prompt:
            raise ValueError("Промпт не должен быть пустым.")

        if image.content_type not in ALLOWED_IMAGE_TYPES:
            raise ValueError("Поддерживаются только JPG, PNG и WEBP изображения.")

        image_bytes = await image.read()
        if not image_bytes:
            raise ValueError("Файл изображения пустой.")

        if len(image_bytes) > settings.max_upload_size_mb * 1024 * 1024:
            raise ValueError(f"Размер файла не должен превышать {settings.max_upload_size_mb} MB.")

        pose_image_bytes: bytes | None = None
        pose_filename: str | None = None
        pose_content_type: str | None = None
        if pose_image is not None:
            if pose_image.content_type not in ALLOWED_IMAGE_TYPES:
                raise ValueError("Референс позы должен быть в формате JPG, PNG или WEBP.")

            pose_image_bytes = await pose_image.read()
            if not pose_image_bytes:
                raise ValueError("Файл референса позы пустой.")

            if len(pose_image_bytes) > settings.max_upload_size_mb * 1024 * 1024:
                raise ValueError(f"Размер файла референса позы не должен превышать {settings.max_upload_size_mb} MB.")

            pose_filename = pose_image.filename or "pose-reference.png"
            pose_content_type = pose_image.content_type or "image/png"

        result = await self.flux_client.generate(
            prompt=normalized_prompt,
            image_bytes=image_bytes,
            filename=image.filename or "upload.png",
            content_type=image.content_type or "image/png",
            pose_image_bytes=pose_image_bytes,
            pose_filename=pose_filename,
            pose_content_type=pose_content_type,
        )

        return GenerationResponse(
            generation_id=str(uuid4()),
            status="done",
            prompt=normalized_prompt,
            source_filename=image.filename or "upload.png",
            provider=result.provider,
            result_image_data_url=result.data_url,
            detail=result.detail,
        )


generation_service = GenerationService()

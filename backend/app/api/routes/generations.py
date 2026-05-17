from fastapi import APIRouter, File, Form, UploadFile
from httpx import HTTPError, HTTPStatusError, ReadTimeout

from app.core.exceptions import BadRequestException
from app.schemas.generations import GenerationResponse
from app.services.generation_service import generation_service

router = APIRouter(prefix="/generations", tags=["generations"])


@router.post("", response_model=GenerationResponse)
async def create_generation(
    prompt: str = Form(...),
    image: UploadFile = File(...),
    pose_image: UploadFile | None = File(default=None),
) -> GenerationResponse:
    try:
        return await generation_service.create_generation(prompt=prompt, image=image, pose_image=pose_image)
    except ValueError as error:
        raise BadRequestException(detail=str(error)) from error
    except ReadTimeout as error:
        raise BadRequestException(
            detail=(
                "Локальная генерация через FLUX выполняется слишком долго. "
                "Inference service запущен, но на CPU модель Flux Dev не успевает вернуть результат вовремя."
            )
        ) from error
    except HTTPError as error:
        if isinstance(error, HTTPStatusError) and error.response is not None:
            try:
                payload = error.response.json()
            except ValueError:
                payload = None

            detail = payload.get("detail") if isinstance(payload, dict) else None
            if detail:
                raise BadRequestException(detail=str(detail)) from error

        raise BadRequestException(
            detail="Не удалось получить ответ от локального FLUX API. Проверьте, что inference service запущен."
        ) from error


@router.get("")
def list_generations() -> dict[str, str]:
    return {"message": "Not implemented yet"}


@router.get("/{generation_id}")
def get_generation(generation_id: str) -> dict[str, str]:
    return {"generation_id": generation_id, "message": "Not implemented yet"}

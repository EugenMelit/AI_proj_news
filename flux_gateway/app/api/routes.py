from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from httpx import HTTPError

from app.schemas.generation import GatewayGenerationResponse
from app.services.gateway_service import gateway_service
from app.services.comfyui_client import ComfyUIExecutionError

router = APIRouter()


@router.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/generate", response_model=GatewayGenerationResponse)
async def generate(
    prompt: str = Form(...),
    image: UploadFile = File(...),
    pose_image: UploadFile | None = File(default=None),
) -> GatewayGenerationResponse:
    try:
        return await gateway_service.generate(prompt=prompt, image=image, pose_image=pose_image)
    except FileNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
    except ComfyUIExecutionError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
    except TimeoutError as error:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Timed out waiting for ComfyUI to finish generation.",
        ) from error
    except HTTPError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"ComfyUI request failed: {error}",
        ) from error

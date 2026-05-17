import base64
from dataclasses import dataclass

import httpx


@dataclass
class FluxGenerationResult:
    provider: str
    mime_type: str
    image_bytes: bytes
    detail: str | None = None

    @property
    def data_url(self) -> str:
        encoded = base64.b64encode(self.image_bytes).decode("utf-8")
        return f"data:{self.mime_type};base64,{encoded}"


class FluxLocalClient:
    def __init__(self, base_url: str, timeout_seconds: float = 180.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    async def generate(
        self,
        *,
        prompt: str,
        image_bytes: bytes,
        filename: str,
        content_type: str,
        pose_image_bytes: bytes | None = None,
        pose_filename: str | None = None,
        pose_content_type: str | None = None,
    ) -> FluxGenerationResult:
        payload = {"prompt": prompt}
        files = {
            "image": (filename, image_bytes, content_type),
        }
        if pose_image_bytes is not None and pose_filename and pose_content_type:
            files["pose_image"] = (pose_filename, pose_image_bytes, pose_content_type)

        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            response = await client.post(f"{self.base_url}/generate", data=payload, files=files)

        response.raise_for_status()
        response_content_type = response.headers.get("content-type", "")

        if response_content_type.startswith("application/json"):
            body = response.json()
            image_base64 = body.get("image_base64")
            if not image_base64:
                raise ValueError("FLUX local API returned JSON without image_base64")
            mime_type = body.get("mime_type", "image/png")
            return FluxGenerationResult(
                provider=body.get("provider", "flux-local"),
                mime_type=mime_type,
                image_bytes=base64.b64decode(image_base64),
                detail=body.get("detail"),
            )

        mime_type = response_content_type or "image/png"
        return FluxGenerationResult(
            provider="flux-local",
            mime_type=mime_type,
            image_bytes=response.content,
        )

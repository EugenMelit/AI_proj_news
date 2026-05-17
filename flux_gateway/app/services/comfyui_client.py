import base64
from dataclasses import dataclass
from typing import Any
from uuid import uuid4

import httpx


class ComfyUIExecutionError(RuntimeError):
    pass


@dataclass
class ComfyImageResult:
    prompt_id: str
    filename: str
    subfolder: str
    folder_type: str
    image_bytes: bytes
    mime_type: str

    @property
    def image_base64(self) -> str:
        return base64.b64encode(self.image_bytes).decode("utf-8")


class ComfyUIClient:
    def __init__(self, *, base_url: str, timeout_seconds: float) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    async def upload_image(self, *, image_bytes: bytes, filename: str, content_type: str, image_type: str) -> str:
        form_data = {"type": image_type, "overwrite": "true"}
        files = {"image": (filename, image_bytes, content_type)}

        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            response = await client.post(f"{self.base_url}/upload/image", data=form_data, files=files)

        response.raise_for_status()
        payload = response.json()
        return payload.get("name", filename)

    async def queue_prompt(self, *, workflow: dict[str, Any]) -> str:
        payload = {"prompt": workflow, "client_id": str(uuid4())}
        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            response = await client.post(f"{self.base_url}/prompt", json=payload)

        response.raise_for_status()
        body = response.json()
        prompt_id = body.get("prompt_id")
        if not prompt_id:
            raise ValueError("ComfyUI did not return prompt_id")
        return prompt_id

    async def poll_for_result(self, *, prompt_id: str, output_node_id: str, poll_interval_seconds: float, max_poll_attempts: int) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            for _ in range(max_poll_attempts):
                response = await client.get(f"{self.base_url}/history/{prompt_id}")
                response.raise_for_status()
                history = response.json()
                prompt_history = history.get(prompt_id)
                if prompt_history:
                    status = prompt_history.get("status", {})
                    if status.get("status_str") == "error":
                        raise ComfyUIExecutionError(self._extract_execution_error(status=status))

                if prompt_history and "outputs" in prompt_history:
                    outputs = prompt_history["outputs"]
                    if output_node_id in outputs:
                        return outputs[output_node_id]
                    if outputs:
                        first_key = next(iter(outputs))
                        return outputs[first_key]
                await self._sleep(poll_interval_seconds)

        raise TimeoutError("Timed out waiting for ComfyUI generation result")

    def _extract_execution_error(self, *, status: dict[str, Any]) -> str:
        messages = status.get("messages") or []
        for message_type, payload in reversed(messages):
            if message_type != "execution_error":
                continue

            node_id = payload.get("node_id", "unknown")
            node_type = payload.get("node_type", "unknown")
            exception_message = (payload.get("exception_message") or "ComfyUI execution failed").strip()
            return f"ComfyUI execution error in node {node_id} ({node_type}): {exception_message}"

        return "ComfyUI execution failed"

    async def download_image(self, *, prompt_id: str, output_payload: dict[str, Any]) -> ComfyImageResult:
        images = output_payload.get("images") or []
        if not images:
            raise ValueError("ComfyUI output does not contain images")

        first_image = images[0]
        filename = first_image["filename"]
        subfolder = first_image.get("subfolder", "")
        folder_type = first_image.get("type", "output")

        params = {"filename": filename, "subfolder": subfolder, "type": folder_type}
        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            response = await client.get(f"{self.base_url}/view", params=params)

        response.raise_for_status()
        mime_type = response.headers.get("content-type", "image/png")
        return ComfyImageResult(
            prompt_id=prompt_id,
            filename=filename,
            subfolder=subfolder,
            folder_type=folder_type,
            image_bytes=response.content,
            mime_type=mime_type,
        )

    async def _sleep(self, seconds: float) -> None:
        import asyncio

        await asyncio.sleep(seconds)

from io import BytesIO
from random import SystemRandom

from fastapi import UploadFile
from PIL import Image, ImageOps

from app.core.config import settings
from app.schemas.generation import GatewayGenerationResponse
from app.services.comfyui_client import ComfyUIClient
from app.services.workflow_template import WorkflowTemplateService

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


class GatewayService:
    def __init__(self) -> None:
        self.comfyui = ComfyUIClient(
            base_url=settings.comfyui_base_url,
            timeout_seconds=settings.request_timeout_seconds,
        )
        self.workflow_template = WorkflowTemplateService(settings.workflow_path)
        self.pose_workflow_template = WorkflowTemplateService(settings.pose_workflow_path)

    async def generate(self, *, prompt: str, image: UploadFile, pose_image: UploadFile | None = None) -> GatewayGenerationResponse:
        normalized_prompt = prompt.strip()
        if not normalized_prompt:
            raise ValueError("Prompt must not be empty.")

        if image.content_type not in ALLOWED_IMAGE_TYPES:
            raise ValueError("Supported formats: JPG, PNG, WEBP.")

        image_bytes = await image.read()
        if not image_bytes:
            raise ValueError("Uploaded image is empty.")

        if len(image_bytes) > settings.max_upload_size_mb * 1024 * 1024:
            raise ValueError(f"File size must be <= {settings.max_upload_size_mb} MB.")

        prepared_image_bytes, prepared_content_type, prepared_filename, image_note = self._prepare_image_for_generation(
            image_bytes=image_bytes,
            filename=image.filename or "input.png",
            content_type=image.content_type or "image/png",
        )

        comfy_image_name = await self.comfyui.upload_image(
            image_bytes=prepared_image_bytes,
            filename=prepared_filename,
            content_type=prepared_content_type,
            image_type=settings.comfyui_upload_type,
        )

        pose_image_note = ""
        comfy_pose_image_name: str | None = None
        if pose_image is not None:
            if pose_image.content_type not in ALLOWED_IMAGE_TYPES:
                raise ValueError("Pose reference must be JPG, PNG or WEBP.")

            pose_image_bytes = await pose_image.read()
            if not pose_image_bytes:
                raise ValueError("Pose reference image is empty.")

            if len(pose_image_bytes) > settings.max_upload_size_mb * 1024 * 1024:
                raise ValueError(f"Pose reference size must be <= {settings.max_upload_size_mb} MB.")

            if not settings.pose_controlnet_name.strip():
                raise ValueError(
                    "Pose ControlNet model is not configured. Set POSE_CONTROLNET_NAME in flux_gateway/.env and place the file into ComfyUI/models/controlnet."
                )

            prepared_pose_bytes, prepared_pose_content_type, prepared_pose_filename, pose_image_note = self._prepare_image_for_generation(
                image_bytes=pose_image_bytes,
                filename=pose_image.filename or "pose-reference.png",
                content_type=pose_image.content_type or "image/png",
            )

            comfy_pose_image_name = await self.comfyui.upload_image(
                image_bytes=prepared_pose_bytes,
                filename=prepared_pose_filename,
                content_type=prepared_pose_content_type,
                image_type=settings.comfyui_upload_type,
            )

        seed = SystemRandom().randrange(0, 2**32)

        if comfy_pose_image_name:
            workflow = self.pose_workflow_template.render(
                replacements={
                    settings.prompt_placeholder: normalized_prompt,
                    settings.input_image_placeholder: comfy_image_name,
                    settings.pose_image_placeholder: comfy_pose_image_name,
                    settings.negative_prompt_placeholder: settings.negative_prompt,
                    settings.checkpoint_name_placeholder: settings.comfyui_checkpoint_name,
                    settings.controlnet_name_placeholder: settings.pose_controlnet_name,
                    settings.steps_placeholder: settings.comfyui_steps,
                    settings.cfg_placeholder: settings.comfyui_cfg,
                    settings.denoise_placeholder: settings.comfyui_denoise,
                    settings.sampler_name_placeholder: settings.comfyui_sampler_name,
                    settings.scheduler_placeholder: settings.comfyui_scheduler,
                    settings.seed_placeholder: seed,
                    settings.filename_prefix_placeholder: f"{settings.comfyui_filename_prefix}_pose",
                    settings.controlnet_strength_placeholder: settings.pose_controlnet_strength,
                    settings.controlnet_start_percent_placeholder: settings.pose_controlnet_start_percent,
                    settings.controlnet_end_percent_placeholder: settings.pose_controlnet_end_percent,
                },
            )
            output_node_id = settings.pose_output_node_id
        else:
            workflow = self.workflow_template.render(
                replacements={
                    settings.prompt_placeholder: normalized_prompt,
                    settings.input_image_placeholder: comfy_image_name,
                    settings.negative_prompt_placeholder: settings.negative_prompt,
                    settings.checkpoint_name_placeholder: settings.comfyui_checkpoint_name,
                    settings.steps_placeholder: settings.comfyui_steps,
                    settings.cfg_placeholder: settings.comfyui_cfg,
                    settings.denoise_placeholder: settings.comfyui_denoise,
                    settings.sampler_name_placeholder: settings.comfyui_sampler_name,
                    settings.scheduler_placeholder: settings.comfyui_scheduler,
                    settings.seed_placeholder: seed,
                    settings.filename_prefix_placeholder: settings.comfyui_filename_prefix,
                },
            )
            output_node_id = settings.output_node_id

        prompt_id = await self.comfyui.queue_prompt(workflow=workflow)
        output_payload = await self.comfyui.poll_for_result(
            prompt_id=prompt_id,
            output_node_id=output_node_id,
            poll_interval_seconds=settings.poll_interval_seconds,
            max_poll_attempts=settings.max_poll_attempts,
        )
        result = await self.comfyui.download_image(prompt_id=prompt_id, output_payload=output_payload)

        pose_note = ""
        if comfy_pose_image_name:
            pose_note = (
                f", pose_controlnet={settings.pose_controlnet_name}, pose_strength={settings.pose_controlnet_strength}"
                f", pose_reference={comfy_pose_image_name}{pose_image_note}"
            )

        return GatewayGenerationResponse(
            provider="flux-local-comfyui",
            mime_type=result.mime_type,
            image_base64=result.image_base64,
            detail=(
                f"Generated via ComfyUI with prompt_id={prompt_id}, "
                f"checkpoint={settings.comfyui_checkpoint_name}, seed={seed}"
                f"{image_note}{pose_note}"
            ),
            prompt_id=prompt_id,
        )

    def _prepare_image_for_generation(
        self,
        *,
        image_bytes: bytes,
        filename: str,
        content_type: str,
    ) -> tuple[bytes, str, str, str]:
        with Image.open(BytesIO(image_bytes)) as image:
            normalized = ImageOps.exif_transpose(image)
            if normalized.mode not in {"RGB", "L"}:
                normalized = normalized.convert("RGB")
            elif normalized.mode == "L":
                normalized = normalized.convert("RGB")

            original_width, original_height = normalized.size
            target_width, target_height = self._scaled_dimensions(
                width=original_width,
                height=original_height,
                max_side=settings.max_input_image_side,
            )

            resized = normalized
            if (target_width, target_height) != (original_width, original_height):
                resized = normalized.resize((target_width, target_height), Image.Resampling.LANCZOS)

            output = BytesIO()
            resized.save(
                output,
                format=settings.output_image_format,
                quality=settings.output_image_quality,
                optimize=True,
            )

        prepared_filename = self._normalized_filename(filename=filename)
        resize_note = ""
        if (target_width, target_height) != (original_width, original_height):
            resize_note = f", resized_input={original_width}x{original_height}->{target_width}x{target_height}"

        return output.getvalue(), "image/jpeg", prepared_filename, resize_note

    def _scaled_dimensions(self, *, width: int, height: int, max_side: int) -> tuple[int, int]:
        largest_side = max(width, height)
        scale = min(1.0, max_side / largest_side)
        scaled_width = max(64, int(width * scale))
        scaled_height = max(64, int(height * scale))
        return self._align_to_multiple_of_eight(scaled_width), self._align_to_multiple_of_eight(scaled_height)

    def _align_to_multiple_of_eight(self, value: int) -> int:
        aligned = max(64, value - (value % 8))
        return aligned if aligned > 0 else 64

    def _normalized_filename(self, *, filename: str) -> str:
        stem = filename.rsplit('.', 1)[0] if '.' in filename else filename
        safe_stem = stem or 'input'
        return f"{safe_stem}.jpg"


gateway_service = GatewayService()

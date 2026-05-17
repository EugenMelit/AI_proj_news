from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "FLUX Gateway"
    host: str = "0.0.0.0"
    port: int = 8001
    comfyui_base_url: str = "http://127.0.0.1:8188"
    comfyui_upload_type: str = "input"
    workflow_template_path: str = "workflows/flux_edit_workflow.json"
    pose_workflow_template_path: str = "workflows/flux_pose_control_workflow.json"
    prompt_placeholder: str = "{{PROMPT}}"
    negative_prompt_placeholder: str = "{{NEGATIVE_PROMPT}}"
    input_image_placeholder: str = "{{INPUT_IMAGE}}"
    pose_image_placeholder: str = "{{POSE_IMAGE}}"
    checkpoint_name_placeholder: str = "{{CHECKPOINT_NAME}}"
    controlnet_name_placeholder: str = "{{CONTROLNET_NAME}}"
    steps_placeholder: str = "{{STEPS}}"
    cfg_placeholder: str = "{{CFG}}"
    denoise_placeholder: str = "{{DENOISE}}"
    sampler_name_placeholder: str = "{{SAMPLER_NAME}}"
    scheduler_placeholder: str = "{{SCHEDULER}}"
    seed_placeholder: str = "{{SEED}}"
    filename_prefix_placeholder: str = "{{FILENAME_PREFIX}}"
    controlnet_strength_placeholder: str = "{{CONTROLNET_STRENGTH}}"
    controlnet_start_percent_placeholder: str = "{{CONTROLNET_START_PERCENT}}"
    controlnet_end_percent_placeholder: str = "{{CONTROLNET_END_PERCENT}}"
    output_node_id: str = "8"
    pose_output_node_id: str = "11"
    negative_prompt: str = ""
    comfyui_checkpoint_name: str = "flux1-schnell-fp8.safetensors"
    pose_controlnet_name: str = ""
    comfyui_steps: int = 4
    comfyui_cfg: float = 1.0
    comfyui_denoise: float = 0.35
    comfyui_sampler_name: str = "euler"
    comfyui_scheduler: str = "simple"
    comfyui_filename_prefix: str = "flux_schnell_edit"
    pose_controlnet_strength: float = 1.15
    pose_controlnet_start_percent: float = 0.0
    pose_controlnet_end_percent: float = 0.82
    request_timeout_seconds: float = 180.0
    poll_interval_seconds: float = 1.5
    max_poll_attempts: int = 120
    max_upload_size_mb: int = 10
    max_input_image_side: int = 768
    output_image_format: str = "JPEG"
    output_image_quality: int = 90
    allowed_origins: list[str] = Field(default_factory=lambda: ["http://localhost:8000", "http://127.0.0.1:8000"])

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def workflow_path(self) -> Path:
        return Path(self.workflow_template_path)

    @property
    def pose_workflow_path(self) -> Path:
        return Path(self.pose_workflow_template_path)


settings = Settings()

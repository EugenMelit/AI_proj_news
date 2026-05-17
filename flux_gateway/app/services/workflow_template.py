import json
from copy import deepcopy
from pathlib import Path
from typing import Any


class WorkflowTemplateService:
    def __init__(self, template_path: Path) -> None:
        self.template_path = template_path

    def load_template(self) -> dict[str, Any]:
        if not self.template_path.exists():
            raise FileNotFoundError(
                f"Workflow template not found: {self.template_path}. Export your ComfyUI workflow to this path."
            )

        with self.template_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def render(
        self,
        *,
        replacements: dict[str, str | int | float],
    ) -> dict[str, Any]:
        template = self.load_template()
        rendered = deepcopy(template)
        return self._replace_values(rendered, replacements=replacements)

    def _replace_values(self, value: Any, *, replacements: dict[str, str | int | float]) -> Any:
        if isinstance(value, dict):
            return {key: self._replace_values(item, replacements=replacements) for key, item in value.items()}
        if isinstance(value, list):
            return [self._replace_values(item, replacements=replacements) for item in value]
        if isinstance(value, str):
            for placeholder, replacement in replacements.items():
                if value == placeholder:
                    return replacement
                value = value.replace(placeholder, str(replacement))
            return value
        return value

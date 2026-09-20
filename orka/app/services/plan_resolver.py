import json
from typing import Any

from app.core.config import settings
from litellm import acompletion
from pydantic import BaseModel, ConfigDict
from app.services.plan_resolver_prompt import SYSTEM_PROMPT

class ResolvedStep(BaseModel):
    """Represents one resolved execution step."""

    model_config = ConfigDict(extra="forbid")

    step_id: str
    workload_type: str
    parameters: dict[str, Any]
    depends_on: list[str]


class ResolvedPlan(BaseModel):
    """Represents the complete resolved ORKA DAG."""

    model_config = ConfigDict(extra="forbid")

    name: str
    steps: list[ResolvedStep]


class PlanResolver:
    """Resolves a raw ORKA DAG using the configured AI model."""



    def __init__(self) -> None:
        """Load AI configuration from the centralized settings."""

        self.model = settings.ORKA_AI_MODEL
        self.api_key = settings.ORKA_AI_API_KEY

        if not self.model:
            raise RuntimeError("ORKA_AI_MODEL is not configured.")

    async def resolve(self, workflow: dict[str, Any]) -> dict[str, Any]:
        """Resolve the raw DAG and return the complete resolved DAG."""

        self._validate_input(workflow)

        response = await acompletion(
            model=self.model,
            api_key=self.api_key,
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": json.dumps(workflow),
                },
            ],
            response_format=ResolvedPlan,
        )

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("AI resolver returned an empty response.")

        try:
            resolved_plan = ResolvedPlan.model_validate_json(content)
        except Exception as exc:
            raise RuntimeError("AI returned an invalid resolved DAG.") from exc

        resolved_workflow = resolved_plan.model_dump(mode="json")

        raw_step_ids = {step["step_id"] for step in workflow["steps"]}
        resolved_step_ids = {step["step_id"] for step in resolved_workflow["steps"]}
        
        if raw_step_ids != resolved_step_ids:
            raise ValueError("AI resolver did not preserve all workflow steps.")
        
        self._validate_resolved_plan(resolved_workflow)
        
        return resolved_workflow

    @staticmethod
    def _validate_input(workflow: dict[str, Any]) -> None:
        """Validate basic DAG invariants before calling the AI."""

        if not isinstance(workflow.get("name"), str) or not workflow["name"]:
            raise ValueError("Workflow must contain a valid name.")

        steps = workflow.get("steps")

        if not isinstance(steps, list) or not steps:
            raise ValueError("Workflow must contain at least one step.")

        step_ids = set()

        for step in steps:
            if not isinstance(step, dict):
                raise ValueError("Every workflow step must be an object.")

            step_id = step.get("step_id")

            if not isinstance(step_id, str) or not step_id:
                raise ValueError("Every step must contain a valid step_id.")

            if step_id in step_ids:
                raise ValueError(f"Duplicate step_id: {step_id}")

            step_ids.add(step_id)

        for step in steps:
            for dependency in step.get("depends_on", []):
                if dependency not in step_ids:
                        raise ValueError(f"Step '{step['step_id']}' depends on unknown "f"step '{dependency}'.")

    @staticmethod
    def _validate_resolved_plan(plan: dict[str, Any]) -> None:
        """Validate DAG invariants after AI resolution."""

        steps = plan.get("steps", [])

        if not steps:
            raise ValueError("AI resolver returned an empty DAG.")

        step_ids = {step["step_id"] for step in steps}

        if len(step_ids) != len(steps):
            raise ValueError("AI resolver returned duplicate step IDs.")

        for step in steps:
            for dependency in step["depends_on"]:
                if dependency not in step_ids:
                    raise ValueError(
                f"AI resolver introduced unknown dependency "
                f"'{dependency}' in step '{step['step_id']}'."
            )
from fastapi import APIRouter, HTTPException, status

from app.schemas.job_schemas import JobCreateRequest
from app.services.plan_resolver import PlanResolver, ResolvedPlan


router = APIRouter(prefix="/plan_resolve", tags=["Plan Resolution"])


@router.post("", response_model=ResolvedPlan, status_code=status.HTTP_200_OK)
async def resolve_plan(request: JobCreateRequest) -> ResolvedPlan:
    """Resolve a raw DAG and return the complete resolved DAG."""
    try:
        workflow = request.model_dump(mode="json")
        resolved_workflow = await PlanResolver().resolve(workflow)

        return ResolvedPlan.model_validate(resolved_workflow)

    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY,detail="Plan resolution failed.") from exc
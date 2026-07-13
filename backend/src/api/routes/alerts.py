from typing import Annotated
from fastapi import APIRouter, Depends, Query

from src.api.deps import get_alert_service
from src.schemas.alert import AlertListResponse
from src.services.alert_service import AlertService

router = APIRouter(tags=["alerts"])


@router.get("/alerts", response_model=AlertListResponse)
async def list_alerts(
        service: Annotated[AlertService, Depends(get_alert_service)],
        limit: int = Query(50, ge=1, le=100),
        offset: int = Query(0, ge=0),
):
    items, total = await service.list_alerts(limit=limit, offset=offset)

    return AlertListResponse(
        items=items,
        total=total,
        limit=limit,
        offset=offset
    )

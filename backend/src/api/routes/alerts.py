from typing import Annotated
from fastapi import APIRouter, Depends

from src.api.deps import get_alert_service
from src.schemas.alert import AlertItem
from src.services.alert_service import AlertService

router = APIRouter(tags=["alerts"])


@router.get("/alerts", response_model=list[AlertItem])
async def list_alerts(service: Annotated[AlertService, Depends(get_alert_service)]):
    return await service.list_alerts()

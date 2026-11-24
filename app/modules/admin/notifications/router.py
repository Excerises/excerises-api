from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.database.schemas import User
from app.modules.auth.dependencies import require_admin
from app.modules.notifications.schemas import (
    NotificationCreateRequest,
    NotificationReadResponse,
)
from app.modules.notifications.service import create_notification
from app.shared.model import ApiResponse, api_response

router = APIRouter(
    prefix="/admin/notifications",
    tags=["Admin - Notifications"],
    dependencies=[Depends(require_admin)],
)


@router.post(
    "/",
    response_model=ApiResponse[NotificationReadResponse],
    status_code=status.HTTP_201_CREATED,
)
async def admin_send_notification(
    body: NotificationCreateRequest,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    notification = await create_notification(
        db, body.user_id, body.title, body.description
    )
    return api_response("notification sent successfully", notification)

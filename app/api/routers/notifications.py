from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, List, Any
from app.models.notification import NotificationModel
from app.core.auth import get_current_user

router = APIRouter()
notification_model = NotificationModel()

@router.get("/", response_model=List[Dict[str, Any]])
async def get_notifications(current_user: Dict = Depends(get_current_user)):
    """Get all notifications for the current user"""
    return await notification_model.get_notifications(current_user["id"])

@router.put("/{notification_id}/read", response_model=Dict[str, Any])
async def mark_notification_read(notification_id: str, current_user: Dict = Depends(get_current_user)):
    """Mark a notification as read"""
    result = await notification_model.mark_as_read(notification_id, current_user["id"])
    
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["error"]
        )
    
    return {"success": True}
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, List, Any
from pydantic import BaseModel
from app.models.mentorship import MentorshipModel
from app.core.auth import get_current_user

router = APIRouter()
mentorship_model = MentorshipModel()

class MentorshipRequest(BaseModel):
    mentor_id: str
    message: str

@router.post("/request", response_model=Dict[str, Any])
async def request_mentorship(request_data: MentorshipRequest, current_user: Dict = Depends(get_current_user)):
    """Request mentorship from a mentor"""
    result = await mentorship_model.request_mentorship(
        mentee_id=current_user["id"],
        mentor_id=request_data.mentor_id,
        message=request_data.message
    )
    
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["error"]
        )
    
    return result

@router.get("/mentors", response_model=List[Dict[str, Any]])
async def get_mentors(current_user: Dict = Depends(get_current_user)):
    """Get all available mentors"""
    return await mentorship_model.get_mentors()

@router.get("/requests", response_model=List[Dict[str, Any]])
async def get_mentorship_requests(current_user: Dict = Depends(get_current_user)):
    """Get all mentorship requests for the current user"""
    return await mentorship_model.get_mentorship_requests(current_user["id"])

@router.put("/requests/{request_id}/accept", response_model=Dict[str, Any])
async def accept_mentorship_request(request_id: str, current_user: Dict = Depends(get_current_user)):
    """Accept a mentorship request"""
    result = await mentorship_model.update_mentorship_status(
        request_id=request_id,
        user_id=current_user["id"],
        status="accepted"
    )
    
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["error"]
        )
    
    return {"success": True}

@router.put("/requests/{request_id}/reject", response_model=Dict[str, Any])
async def reject_mentorship_request(request_id: str, current_user: Dict = Depends(get_current_user)):
    """Reject a mentorship request"""
    result = await mentorship_model.update_mentorship_status(
        request_id=request_id,
        user_id=current_user["id"],
        status="rejected"
    )
    
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["error"]
        )
    
    return {"success": True}
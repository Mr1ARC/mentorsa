from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, List, Any, Optional
from pydantic import BaseModel
from app.models.post import PostModel
from app.core.auth import get_current_user

router = APIRouter()
post_model = PostModel()

class PostCreate(BaseModel):
    content: str
    post_type: str = "text"

class CommentCreate(BaseModel):
    content: str

@router.post("/", response_model=Dict[str, Any])
async def create_post(post_data: PostCreate, current_user: Dict = Depends(get_current_user)):
    """Create a new post"""
    result = await post_model.create_post(
        user_id=current_user["id"],
        content=post_data.content,
        post_type=post_data.post_type
    )
    
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["error"]
        )
    
    return result

@router.get("/", response_model=List[Dict[str, Any]])
async def get_posts(current_user: Dict = Depends(get_current_user)):
    """Get all posts"""
    return await post_model.get_posts()

@router.post("/{post_id}/like", response_model=Dict[str, Any])
async def like_post(post_id: str, current_user: Dict = Depends(get_current_user)):
    """Like a post"""
    result = await post_model.like_post(post_id, current_user["id"])
    
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["error"]
        )
    
    return {"success": True}

@router.post("/{post_id}/comment", response_model=Dict[str, Any])
async def comment_on_post(post_id: str, comment_data: CommentCreate, current_user: Dict = Depends(get_current_user)):
    """Comment on a post"""
    result = await post_model.add_comment(
        post_id=post_id,
        user_id=current_user["id"],
        content=comment_data.content
    )
    
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["error"]
        )
    
    return result
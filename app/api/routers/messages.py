from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, List, Any
from pydantic import BaseModel
from app.models.message import MessageModel
from app.core.auth import get_current_user

router = APIRouter()
message_model = MessageModel()

class MessageCreate(BaseModel):
    receiver_id: str
    content: str
    message_type: str = "text"

@router.post("/", response_model=Dict[str, Any])
async def send_message(message: MessageCreate, current_user: Dict = Depends(get_current_user)):
    """Send a message to another user"""
    result = await message_model.create_message(
        sender_id=current_user["id"],
        receiver_id=message.receiver_id,
        content=message.content,
        message_type=message.message_type
    )
    
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["error"]
        )
    
    return result

@router.get("/conversations", response_model=List[Dict[str, Any]])
async def get_conversations(current_user: Dict = Depends(get_current_user)):
    """Get all conversations for the current user"""
    return await message_model.get_conversations(current_user["id"])

@router.get("/{conversation_id}", response_model=List[Dict[str, Any]])
async def get_messages(conversation_id: str, current_user: Dict = Depends(get_current_user)):
    """Get all messages in a conversation"""
    return await message_model.get_messages_by_conversation(conversation_id, current_user["id"])
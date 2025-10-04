from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from app.services.socket_manager import socket_manager
from app.models.user import UserModel
from typing import Optional

router = APIRouter()
user_model = UserModel()

@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(None)
):
    """WebSocket endpoint for real-time communication"""
    if not token:
        await websocket.close(code=1008, reason="No token provided")
        return
    
    user_id = await user_model.verify_token(token)
    if not user_id:
        await websocket.close(code=1008, reason="Invalid token")
        return
    
    await socket_manager.connect(websocket, user_id)
    
    try:
        while True:
            data = await websocket.receive_json()
            
            # Process message based on type
            message_type = data.get('type')
            
            if message_type == 'message':
                # Handle chat message
                receiver_id = data.get('receiver_id')
                if receiver_id:
                    await socket_manager.send_personal_message(data, receiver_id)
            
            elif message_type == 'notification':
                # Handle notification
                receiver_id = data.get('receiver_id')
                if receiver_id:
                    await socket_manager.send_personal_message(data, receiver_id)
            
            elif message_type == 'broadcast':
                # Handle broadcast message
                await socket_manager.broadcast(data, exclude_user_id=user_id)
    
    except WebSocketDisconnect:
        socket_manager.disconnect(user_id)
    except Exception:
        socket_manager.disconnect(user_id)
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Dict, Any
from pydantic import BaseModel, EmailStr
from app.models.user import UserModel
from app.core.auth import get_current_user

router = APIRouter()
profile_router = APIRouter()
user_model = UserModel()

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    username: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

@router.post("/register", response_model=Dict[str, Any])
async def register(user_data: UserCreate):
    """Register a new user"""
    result = await user_model.create_user(user_data.model_dump())
    
    if 'error' in result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['error']
        )
    
    return result

@router.post("/login", response_model=Dict[str, Any])
async def login(user_data: UserLogin):
    """Login user"""
    result = await user_model.authenticate_user(user_data.email, user_data.password)
    
    if 'error' in result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=result['error']
        )
    
    return result

@profile_router.get("/profile", response_model=Dict[str, Any])
async def get_profile(current_user: Dict = Depends(get_current_user)):
    """Get current user profile"""
    return {
        'id': current_user['id'],
        'name': current_user['name'],
        'email': current_user['email'],
        'username': current_user['username'],
        'bio': current_user.get('bio', ''),
        'profile_image': current_user.get('profile_image', ''),
        'created_at': current_user.get('created_at', '')
    }
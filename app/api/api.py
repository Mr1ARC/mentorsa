from fastapi import APIRouter
from app.api.routers import users, messages, notifications, posts, mentorships

api_router = APIRouter()

api_router.include_router(users.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.profile_router, prefix="/user", tags=["users"])
api_router.include_router(messages.router, prefix="/messages", tags=["messages"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(posts.router, prefix="/posts", tags=["posts"])
api_router.include_router(mentorships.router, prefix="/mentorships", tags=["mentorships"])
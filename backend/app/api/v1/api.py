from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    analytics,
    auth,
    chat,
    folders,
    meetings,
    notifications,
    search,
    summaries,
    tasks,
    transcripts,
    users,
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(folders.router)
api_router.include_router(meetings.router)
api_router.include_router(transcripts.router)
api_router.include_router(summaries.router)
api_router.include_router(tasks.router)
api_router.include_router(chat.router)
api_router.include_router(search.router)
api_router.include_router(analytics.router)
api_router.include_router(notifications.router)
api_router.include_router(admin.router)

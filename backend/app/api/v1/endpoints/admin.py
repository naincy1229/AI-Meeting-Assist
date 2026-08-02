from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.meeting import Meeting
from app.models.user import User
from app.schemas.user import UserRead

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users", response_model=list[UserRead])
def list_users(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    return db.query(User).offset(skip).limit(limit).all()


@router.patch("/users/{user_id}/deactivate", response_model=UserRead)
def deactivate_user(user_id: str, db: Session = Depends(get_db), _admin: User = Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    user.is_active = False
    db.commit()
    db.refresh(user)
    return user


@router.get("/stats")
def platform_stats(db: Session = Depends(get_db), _admin: User = Depends(get_current_admin)):
    total_users = db.query(func.count(User.id)).scalar()
    total_meetings = db.query(func.count(Meeting.id)).scalar()
    total_storage_bytes = db.query(func.coalesce(func.sum(Meeting.file_size_bytes), 0)).scalar()
    active_users = db.query(func.count(User.id)).filter(User.is_active.is_(True)).scalar()

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_meetings": total_meetings,
        "total_storage_mb": round((total_storage_bytes or 0) / (1024 * 1024), 2),
    }


@router.get("/meetings")
def list_all_meetings(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    meetings = db.query(Meeting).offset(skip).limit(limit).all()
    return [
        {
            "id": str(m.id),
            "title": m.title,
            "owner_id": str(m.owner_id),
            "status": m.status,
            "created_at": m.created_at,
        }
        for m in meetings
    ]

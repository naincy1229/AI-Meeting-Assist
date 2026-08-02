import secrets
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.models.enums import MeetingSourceType
from app.models.user import User
from app.repositories.meeting_repository import MeetingRepository
from app.schemas.meeting import (
    MeetingCreate,
    MeetingListItem,
    MeetingRead,
    MeetingShareResponse,
    MeetingUpdate,
)
from app.services.rag_service import RagService
from app.services.storage_service import get_storage
from app.tasks.meeting_tasks import process_meeting

router = APIRouter(prefix="/meetings", tags=["Meetings"])


def _extension_ok(filename: str) -> MeetingSourceType:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext in settings.ALLOWED_AUDIO_EXTENSIONS:
        return MeetingSourceType.AUDIO_UPLOAD
    if ext in settings.ALLOWED_VIDEO_EXTENSIONS:
        return MeetingSourceType.VIDEO_UPLOAD
    raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Unsupported file type: .{ext}")


@router.post("/upload", response_model=MeetingRead, status_code=status.HTTP_201_CREATED)
async def upload_meeting(
    title: str = Form(...),
    meeting_date: datetime = Form(...),
    notes: str = Form(None),
    tags: str = Form(""),  # comma-separated
    folder_id: uuid.UUID | None = Form(None),
    participant_names: str = Form(""),  # comma-separated
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    source_type = _extension_ok(file.filename)
    file_bytes = await file.read()

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(file_bytes) > max_bytes:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, f"File exceeds {settings.MAX_UPLOAD_SIZE_MB}MB limit")

    storage = get_storage()
    storage_key = storage.save(file_bytes, file.filename)

    data = MeetingCreate(
        title=title,
        meeting_date=meeting_date,
        notes=notes,
        tags=[t.strip() for t in tags.split(",") if t.strip()],
        folder_id=folder_id,
        participant_names=[n.strip() for n in participant_names.split(",") if n.strip()],
    )

    meeting = MeetingRepository(db).create(user.id, data, source_type)
    meeting.file_path = storage_key
    meeting.file_size_bytes = len(file_bytes)
    db.commit()
    db.refresh(meeting)

    process_meeting.delay(str(meeting.id))
    return meeting


@router.post("", response_model=MeetingRead, status_code=status.HTTP_201_CREATED)
def create_meeting_record(
    data: MeetingCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Create a meeting record without a file yet — e.g. for live recording sessions
    where audio is streamed/uploaded in a follow-up call."""
    return MeetingRepository(db).create(user.id, data, MeetingSourceType.LIVE_RECORDING)


@router.get("", response_model=list[MeetingListItem])
def list_meetings(
    skip: int = 0,
    limit: int = 20,
    folder_id: uuid.UUID | None = None,
    is_archived: bool | None = None,
    is_favorite: bool | None = None,
    keyword: str | None = None,
    tag: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return MeetingRepository(db).list_for_user(
        owner_id=user.id, skip=skip, limit=limit, folder_id=folder_id,
        is_archived=is_archived, is_favorite=is_favorite, keyword=keyword, tag=tag,
    )


@router.get("/{meeting_id}", response_model=MeetingRead)
def get_meeting(meeting_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    meeting = MeetingRepository(db).get_owned(meeting_id, user.id)
    if not meeting:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Meeting not found")
    return meeting


@router.patch("/{meeting_id}", response_model=MeetingRead)
def update_meeting(meeting_id: uuid.UUID, data: MeetingUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    meeting = MeetingRepository(db).get_owned(meeting_id, user.id)
    if not meeting:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Meeting not found")
    return MeetingRepository(db).update(meeting, data)


@router.delete("/{meeting_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_meeting(meeting_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    meeting = MeetingRepository(db).get_owned(meeting_id, user.id)
    if not meeting:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Meeting not found")

    RagService(db).delete_index(meeting.id)
    if meeting.file_path:
        get_storage().delete(meeting.file_path)
    MeetingRepository(db).delete(meeting)
    return None


@router.post("/{meeting_id}/share", response_model=MeetingShareResponse)
def share_meeting(meeting_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    meeting = MeetingRepository(db).get_owned(meeting_id, user.id)
    if not meeting:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Meeting not found")

    if not meeting.share_token:
        meeting.share_token = secrets.token_urlsafe(24)
    meeting.is_shared = True
    db.commit()

    return MeetingShareResponse(
        share_token=meeting.share_token,
        share_url=f"{settings.FRONTEND_URL}shared/{meeting.share_token}",
    )


@router.get("/shared/{share_token}", response_model=MeetingRead)
def get_shared_meeting(share_token: str, db: Session = Depends(get_db)):
    from app.models.meeting import Meeting as MeetingModel

    meeting = db.query(MeetingModel).filter(MeetingModel.share_token == share_token, MeetingModel.is_shared.is_(True)).first()
    if not meeting:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Shared meeting not found")
    return meeting

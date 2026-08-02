import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.folder import Folder
from app.models.meeting import Meeting
from app.models.user import User
from app.schemas.folder import FolderCreate, FolderRead, FolderUpdate

router = APIRouter(prefix="/folders", tags=["Folders"])


@router.post("", response_model=FolderRead, status_code=status.HTTP_201_CREATED)
def create_folder(data: FolderCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    folder = Folder(name=data.name, color=data.color, owner_id=user.id)
    db.add(folder)
    db.commit()
    db.refresh(folder)
    return FolderRead(id=folder.id, name=folder.name, color=folder.color, created_at=folder.created_at, meeting_count=0)


@router.get("", response_model=list[FolderRead])
def list_folders(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    folders = db.query(Folder).filter(Folder.owner_id == user.id).all()
    results = []
    for f in folders:
        count = db.query(Meeting).filter(Meeting.folder_id == f.id).count()
        results.append(FolderRead(id=f.id, name=f.name, color=f.color, created_at=f.created_at, meeting_count=count))
    return results


@router.patch("/{folder_id}", response_model=FolderRead)
def update_folder(folder_id: uuid.UUID, data: FolderUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    folder = db.query(Folder).filter(Folder.id == folder_id, Folder.owner_id == user.id).first()
    if not folder:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Folder not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(folder, key, value)
    db.commit()
    db.refresh(folder)
    count = db.query(Meeting).filter(Meeting.folder_id == folder.id).count()
    return FolderRead(id=folder.id, name=folder.name, color=folder.color, created_at=folder.created_at, meeting_count=count)


@router.delete("/{folder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_folder(folder_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    folder = db.query(Folder).filter(Folder.id == folder_id, Folder.owner_id == user.id).first()
    if not folder:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Folder not found")
    db.delete(folder)
    db.commit()
    return None

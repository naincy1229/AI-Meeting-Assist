import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.task import Task
from app.models.user import User
from app.repositories.meeting_repository import MeetingRepository
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate

router = APIRouter(tags=["Tasks"])


def _assert_meeting_owned(meeting_id: uuid.UUID, db: Session, user: User):
    meeting = MeetingRepository(db).get_owned(meeting_id, user.id)
    if not meeting:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Meeting not found")
    return meeting


@router.get("/meetings/{meeting_id}/tasks", response_model=list[TaskRead])
def list_tasks(meeting_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _assert_meeting_owned(meeting_id, db, user)
    return db.query(Task).filter(Task.meeting_id == meeting_id).order_by(Task.created_at.desc()).all()


@router.post("/meetings/{meeting_id}/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(meeting_id: uuid.UUID, data: TaskCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _assert_meeting_owned(meeting_id, db, user)
    task = Task(meeting_id=meeting_id, **data.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.patch("/tasks/{task_id}", response_model=TaskRead)
def update_task(task_id: uuid.UUID, data: TaskUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Task not found")
    _assert_meeting_owned(task.meeting_id, db, user)

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(task, key, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Task not found")
    _assert_meeting_owned(task.meeting_id, db, user)
    db.delete(task)
    db.commit()
    return None

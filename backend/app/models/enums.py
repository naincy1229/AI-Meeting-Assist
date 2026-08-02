"""Shared enums used across models and schemas."""
import enum


class MeetingStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    TRANSCRIBING = "transcribing"
    SUMMARIZING = "summarizing"
    COMPLETED = "completed"
    FAILED = "failed"
    ARCHIVED = "archived"


class MeetingSourceType(str, enum.Enum):
    AUDIO_UPLOAD = "audio_upload"
    VIDEO_UPLOAD = "video_upload"
    LIVE_RECORDING = "live_recording"


class TaskStatus(str, enum.Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    BLOCKED = "blocked"


class TaskPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class EmailTone(str, enum.Enum):
    PROFESSIONAL = "professional"
    FRIENDLY = "friendly"
    CLIENT = "client"
    MANAGER = "manager"
    TEAM = "team"


class NotificationType(str, enum.Enum):
    UPCOMING_MEETING = "upcoming_meeting"
    PENDING_TASK = "pending_task"
    OVERDUE_TASK = "overdue_task"
    MEETING_READY = "meeting_ready"
    SYSTEM = "system"


class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"

"""
Imports every model so that Base.metadata is fully populated before
Alembic autogenerate or create_all() runs. Import this module (not
individual model files) wherever you need the complete metadata.
"""
from app.core.database import Base  # noqa
from app.models.user import User  # noqa
from app.models.folder import Folder  # noqa
from app.models.meeting import Meeting  # noqa
from app.models.participant import Participant  # noqa
from app.models.transcript import Transcript  # noqa
from app.models.summary import Summary  # noqa
from app.models.task import Task  # noqa
from app.models.embedding import TranscriptEmbedding  # noqa
from app.models.notification import Notification  # noqa

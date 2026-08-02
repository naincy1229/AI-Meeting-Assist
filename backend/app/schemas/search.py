from datetime import datetime

from pydantic import BaseModel


class SearchFilters(BaseModel):
    keyword: str | None = None
    speaker: str | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    topic: str | None = None
    tag: str | None = None
    folder_id: str | None = None

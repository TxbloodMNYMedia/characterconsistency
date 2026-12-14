import uuid
from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Character(SQLModel, table=True):
    """A registered character: one reference image plus the derived character bible."""

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(max_length=200)
    notes: str = Field(default="", max_length=4000)
    bible: str = Field(default="", max_length=20000)
    reference_file_id: str = Field(max_length=200)
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)

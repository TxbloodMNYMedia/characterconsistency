import uuid
from datetime import datetime, timezone

from sqlmodel import Field, SQLModel

from .character import utcnow


class Generation(SQLModel, table=True):
    """One generated image of a character, with the exact inputs that produced it."""

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    character_id: uuid.UUID = Field(foreign_key="character.id", index=True)
    style: str = Field(default="", max_length=500)
    scene: str = Field(default="", max_length=2000)
    clothing: str = Field(default="", max_length=1000)
    pose: str = Field(default="", max_length=1000)
    mood: str = Field(default="", max_length=500)
    lighting: str = Field(default="", max_length=500)
    mode: str = Field(default="hybrid", max_length=20)
    full_prompt: str = Field(default="", max_length=20000)
    image_file_id: str = Field(default="", max_length=200)
    conversation_id: str = Field(default="", max_length=200)
    created_at: datetime = Field(default_factory=utcnow)

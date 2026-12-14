"""Request/response schemas shared by the character API routers."""

import uuid
from datetime import datetime

from db.models.generation import Generation
from pydantic import BaseModel, Field


class CharacterCreateResponse(BaseModel):
    id: uuid.UUID
    name: str
    notes: str
    bible: str
    reference_file_id: str
    image_url: str
    created_at: datetime
    updated_at: datetime


class CharacterPatch(BaseModel):
    name: str | None = Field(default=None, max_length=200)
    notes: str | None = Field(default=None, max_length=4000)
    bible: str | None = Field(default=None, max_length=20000)


class GenerationRequest(BaseModel):
    style: str = Field(default="", max_length=500)
    scene: str = Field(default="", max_length=2000)
    clothing: str = Field(default="", max_length=1000)
    pose: str = Field(default="", max_length=1000)
    mood: str = Field(default="", max_length=500)
    lighting: str = Field(default="", max_length=500)
    mode: str = Field(default="hybrid", pattern="^(hybrid|bible_only)$")


class GenerationResponse(BaseModel):
    id: uuid.UUID
    character_id: uuid.UUID
    style: str
    scene: str
    clothing: str
    pose: str
    mood: str
    lighting: str
    mode: str
    full_prompt: str
    image_file_id: str
    image_url: str
    conversation_id: str
    created_at: datetime


def generation_response(generation: Generation, image_url: str) -> GenerationResponse:
    return GenerationResponse(
        id=generation.id,
        character_id=generation.character_id,
        style=generation.style,
        scene=generation.scene,
        clothing=generation.clothing,
        pose=generation.pose,
        mood=generation.mood,
        lighting=generation.lighting,
        mode=generation.mode,
        full_prompt=generation.full_prompt,
        image_file_id=generation.image_file_id,
        image_url=image_url,
        conversation_id=generation.conversation_id,
        created_at=generation.created_at,
    )

"""Character registration: upload a reference image, derive the character bible."""

import uuid
from datetime import datetime, timezone
from typing import Annotated

from db.models.character import Character
from db.models.generation import Generation
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from mistralai.client import Mistral
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from api.deps import get_mistral, get_session
from api.schemas import (
    CharacterCreateResponse,
    CharacterPatch,
    GenerationRequest,
    GenerationResponse,
    generation_response,
)
from api.services import characters as character_service

router = APIRouter()

MAX_IMAGE_BYTES = 20 * 1024 * 1024
ALLOWED_CONTENT_TYPES = {"image/png", "image/jpeg", "image/webp", "image/gif"}


def _to_response(character: Character, image_url: str) -> CharacterCreateResponse:
    return CharacterCreateResponse(
        id=character.id,
        name=character.name,
        notes=character.notes,
        bible=character.bible,
        reference_file_id=character.reference_file_id,
        image_url=image_url,
        created_at=character.created_at,
        updated_at=character.updated_at,
    )


async def _get_character(session: AsyncSession, character_id: uuid.UUID) -> Character:
    character = await session.get(Character, character_id)
    if character is None:
        raise HTTPException(status_code=404, detail="Character not found")
    return character


@router.post(
    "",
    operation_id="create_character",
    summary="Register a character from one reference image; derives the character bible",
)
async def create_character(
    name: Annotated[str, Form(max_length=200)],
    image: Annotated[UploadFile, File()],
    client: Annotated[Mistral, Depends(get_mistral)],
    session: Annotated[AsyncSession, Depends(get_session)],
    notes: Annotated[str, Form(max_length=4000)] = "",
) -> CharacterCreateResponse:
    if image.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=415, detail=f"Unsupported image type: {image.content_type}")
    content = await image.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty image file")
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds 20 MB")

    file_id = await character_service.upload_reference_image(
        client, filename=image.filename or "reference.png", content=content
    )
    image_url = await character_service.signed_url(client, file_id)
    bible = await character_service.extract_bible(client, image_url)

    character = Character(
        name=name.strip(),
        notes=notes.strip(),
        bible=bible,
        reference_file_id=file_id,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    session.add(character)
    await session.commit()
    await session.refresh(character)
    return _to_response(character, image_url)


@router.get("", operation_id="list_characters", summary="List all registered characters")
async def list_characters(
    client: Annotated[Mistral, Depends(get_mistral)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[CharacterCreateResponse]:
    result = await session.execute(select(Character).order_by(Character.created_at.desc()))
    characters = result.scalars().all()
    responses = []
    for character in characters:
        image_url = await character_service.signed_url(client, character.reference_file_id)
        responses.append(_to_response(character, image_url))
    return responses


@router.get("/{character_id}", operation_id="get_character", summary="Get one character")
async def get_character(
    character_id: uuid.UUID,
    client: Annotated[Mistral, Depends(get_mistral)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> CharacterCreateResponse:
    character = await _get_character(session, character_id)
    image_url = await character_service.signed_url(client, character.reference_file_id)
    return _to_response(character, image_url)


@router.patch("/{character_id}", operation_id="update_character", summary="Edit name, notes or bible")
async def update_character(
    character_id: uuid.UUID,
    patch: CharacterPatch,
    client: Annotated[Mistral, Depends(get_mistral)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> CharacterCreateResponse:
    character = await _get_character(session, character_id)
    if patch.name is not None:
        character.name = patch.name.strip()
    if patch.notes is not None:
        character.notes = patch.notes.strip()
    if patch.bible is not None:
        character.bible = patch.bible
    character.updated_at = datetime.now(timezone.utc)
    session.add(character)
    await session.commit()
    await session.refresh(character)
    image_url = await character_service.signed_url(client, character.reference_file_id)
    return _to_response(character, image_url)


@router.post(
    "/{character_id}/regenerate-bible",
    operation_id="regenerate_bible",
    summary="Re-derive the character bible from the reference image",
)
async def regenerate_bible(
    character_id: uuid.UUID,
    client: Annotated[Mistral, Depends(get_mistral)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> CharacterCreateResponse:
    character = await _get_character(session, character_id)
    image_url = await character_service.signed_url(client, character.reference_file_id)
    character.bible = await character_service.extract_bible(client, image_url)
    character.updated_at = datetime.now(timezone.utc)
    session.add(character)
    await session.commit()
    await session.refresh(character)
    return _to_response(character, image_url)


@router.get("/{character_id}/image", operation_id="character_image", summary="Redirect to the reference image")
async def character_image(
    character_id: uuid.UUID,
    client: Annotated[Mistral, Depends(get_mistral)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    from fastapi.responses import RedirectResponse

    character = await _get_character(session, character_id)
    return RedirectResponse(await character_service.signed_url(client, character.reference_file_id))


@router.post(
    "/{character_id}/generations",
    operation_id="create_generation",
    summary="Generate the character in a new style/scene/clothing",
)
async def create_generation(
    character_id: uuid.UUID,
    request: GenerationRequest,
    client: Annotated[Mistral, Depends(get_mistral)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> GenerationResponse:
    character = await _get_character(session, character_id)
    image_file_id, conversation_id, full_prompt = await character_service.generate_image(
        client,
        bible=character.bible,
        notes=character.notes,
        reference_file_id=character.reference_file_id,
        request=request,
    )
    generation = Generation(
        character_id=character.id,
        style=request.style,
        scene=request.scene,
        clothing=request.clothing,
        pose=request.pose,
        mood=request.mood,
        lighting=request.lighting,
        mode=request.mode,
        full_prompt=full_prompt,
        image_file_id=image_file_id,
        conversation_id=conversation_id,
    )
    session.add(generation)
    await session.commit()
    await session.refresh(generation)
    image_url = await character_service.signed_url(client, image_file_id)
    return generation_response(generation, image_url)


@router.get(
    "/{character_id}/generations",
    operation_id="list_generations",
    summary="List a character's generated images, newest first",
)
async def list_generations(
    character_id: uuid.UUID,
    client: Annotated[Mistral, Depends(get_mistral)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[GenerationResponse]:
    await _get_character(session, character_id)
    result = await session.execute(
        select(Generation)
        .where(Generation.character_id == character_id)
        .order_by(Generation.created_at.desc())
    )
    generations = result.scalars().all()
    responses = []
    for generation in generations:
        image_url = await character_service.signed_url(client, generation.image_file_id)
        responses.append(generation_response(generation, image_url))
    return responses

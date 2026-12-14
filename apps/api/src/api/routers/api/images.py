"""Single generated image: details and the image itself."""

import uuid
from typing import Annotated

from db.models.generation import Generation
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from mistralai.client import Mistral
from sqlalchemy.ext.asyncio import AsyncSession

from api.deps import get_mistral, get_session
from api.schemas import GenerationResponse, generation_response
from api.services import characters as character_service

router = APIRouter()


async def _get_generation(session: AsyncSession, generation_id: uuid.UUID) -> Generation:
    generation = await session.get(Generation, generation_id)
    if generation is None:
        raise HTTPException(status_code=404, detail="Generation not found")
    return generation


@router.get("/{generation_id}", operation_id="get_generation", summary="Get one generation")
async def get_generation(
    generation_id: uuid.UUID,
    client: Annotated[Mistral, Depends(get_mistral)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> GenerationResponse:
    generation = await _get_generation(session, generation_id)
    image_url = await character_service.signed_url(client, generation.image_file_id)
    return generation_response(generation, image_url)


@router.get(
    "/{generation_id}/image",
    operation_id="generation_image",
    summary="Redirect to the generated image",
)
async def generation_image(
    generation_id: uuid.UUID,
    client: Annotated[Mistral, Depends(get_mistral)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> RedirectResponse:
    generation = await _get_generation(session, generation_id)
    return RedirectResponse(await character_service.signed_url(client, generation.image_file_id))

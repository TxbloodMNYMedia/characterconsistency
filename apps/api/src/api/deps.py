"""Shared FastAPI dependencies for the character API routers."""

from collections.abc import AsyncGenerator

from db import get_session_maker
from mistralai.client import Mistral
from sqlalchemy.ext.asyncio import AsyncSession
from utils.mistral import mistral_client


async def get_session() -> AsyncGenerator[AsyncSession]:
    async with get_session_maker()() as session:
        yield session


def get_mistral() -> Mistral:
    return mistral_client()

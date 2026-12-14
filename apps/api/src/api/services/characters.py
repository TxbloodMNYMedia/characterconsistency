"""Character bible extraction and consistent image generation on the Mistral API.

The consistency technique: a vision model turns the reference image into a reusable
"character bible" (face, hair, eyes, proportions, marks, palette). Every generation prompt
carries that bible plus the requested style/scene/clothing, and in hybrid mode the
reference image itself is attached to the generation conversation for maximum likeness.
"""

import asyncio
import time
from typing import Any

from mistralai.client import Mistral

VISION_MODEL = "pixtral-large-latest"
AGENT_MODEL = "mistral-medium-latest"
AGENT_NAME = "character-consistency-generator"
AGENT_INSTRUCTIONS = (
    "You generate images of one registered character. Always preserve the character's "
    "identity exactly as described in the character bible and shown in the reference image: "
    "face shape, eyes, hair, skin tone, proportions and distinguishing marks must stay the "
    "same. Only change what the request asks to change: art style, scene, environment, pose, "
    "clothing, mood and lighting. When in doubt, favor identity over the scene."
)
GENERATION_TIMEOUT_S = 180.0
POLL_INTERVAL_S = 2.0

BIBLE_SYSTEM_PROMPT = (
    "You are a character design analyst. From the reference image, write a precise, reusable "
    "character bible that an image generation model can follow in ANY art style. Cover: face "
    "shape and proportions, eyes (color, shape, spacing), eyebrows, nose, mouth and lips, ears, "
    "hair (color, length, texture, style), skin tone, apparent age, build and posture, clothing "
    "in the reference, and any distinguishing marks (scars, freckles, accessories, jewelry). "
    "Be concrete and visual; avoid personality backstory. Output plain text, no headings "
    "longer than a line, maximum ~400 words."
)

BIBLE_USER_PROMPT = (
    "Analyze this reference image and write the character bible for the depicted character. "
    "Describe only what is visible; do not invent a name or backstory."
)


def _spec_text(request: Any) -> str:
    parts = [
        ("Art style", request.style),
        ("Scene / environment", request.scene),
        ("Clothing / outfit", request.clothing),
        ("Pose / action", request.pose),
        ("Mood / atmosphere", request.mood),
        ("Lighting", request.lighting),
    ]
    return "\n".join(f"{label}: {value.strip()}" for label, value in parts if value.strip())


def compose_generation_prompt(bible: str, notes: str, request: Any) -> str:
    sections = [
        "CHARACTER BIBLE (identity to preserve exactly):",
        bible.strip() or "(no bible available)",
    ]
    if notes.strip():
        sections += ["CHARACTER NOTES:", notes.strip()]
    sections += [
        "REQUESTED VARIATION (change only these):",
        _spec_text(request),
        "Generate one image of this character in the requested style, scene, clothing, pose, "
        "mood and lighting. Keep the character recognizable as the same person.",
    ]
    return "\n\n".join(sections)


async def upload_reference_image(client: Mistral, *, filename: str, content: bytes) -> str:
    uploaded = await client.files.upload_async(
        file={"file_name": filename, "content": content},
    )
    return uploaded.id


async def signed_url(client: Mistral, file_id: str) -> str:
    signed = await client.files.get_signed_url_async(file_id=file_id)
    return signed.url


async def extract_bible(client: Mistral, image_url: str) -> str:
    response = await client.chat.complete_async(
        model=VISION_MODEL,
        messages=[
            {"role": "system", "content": BIBLE_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": image_url},
                    {"type": "text", "text": BIBLE_USER_PROMPT},
                ],
            },
        ],
    )
    content = response.choices[0].message.content
    if isinstance(content, str):
        return content
    return "".join(
        block.get("text", "") for block in content if isinstance(block, dict) and block.get("type") == "text"
    )


_image_agent_id: str | None = None


async def image_agent_id(client: Mistral) -> str:
    """The shared generation agent, created once per process with the image generation tool."""
    global _image_agent_id
    if _image_agent_id is None:
        agent = await client.beta.agents.create_async(
            model=AGENT_MODEL,
            name=AGENT_NAME,
            description="Generates images of a registered character while preserving identity.",
            instructions=AGENT_INSTRUCTIONS,
            tools=[{"type": "image_generation"}],
            completion_args={"temperature": 0.3, "top_p": 0.95},
        )
        _image_agent_id = agent.id
    return _image_agent_id


def _find_image_file_id(node: Any) -> str | None:
    """Depth-first search for an image content block's file id in a conversation output."""
    if isinstance(node, dict):
        if node.get("type") in ("image_url", "image") and node.get("file_id"):
            return str(node["file_id"])
        for value in node.values():
            found = _find_image_file_id(value)
            if found:
                return found
    elif isinstance(node, list):
        for item in node:
            found = _find_image_file_id(item)
            if found:
                return found
    return None


def _conversation_finished(status: Any) -> bool:
    return str(status).upper() not in ("QUEUED", "PENDING", "RUNNING", "IN_PROGRESS")


async def generate_image(
    client: Mistral,
    *,
    bible: str,
    notes: str,
    reference_file_id: str,
    request: Any,
) -> tuple[str, str, str]:
    """Run one generation. Returns (image_file_id, conversation_id, full_prompt)."""
    prompt = compose_generation_prompt(bible, notes, request)
    agent_id = await image_agent_id(client)

    content: list[dict[str, Any]] = [{"type": "text", "text": prompt}]
    if request.mode == "hybrid" and reference_file_id:
        content.insert(
            0,
            {"type": "image_url", "image_url": await signed_url(client, reference_file_id)},
        )

    conversation = await client.beta.conversations.start_async(
        agent_id=agent_id,
        inputs=[{"role": "user", "content": content}],
    )
    conversation_id = conversation.conversation_id

    deadline = time.monotonic() + GENERATION_TIMEOUT_S
    while time.monotonic() < deadline:
        current = await client.beta.conversations.get_async(conversation_id=conversation_id)
        if _conversation_finished(current.status):
            file_id = _find_image_file_id(current.outputs)
            if file_id is None:
                raise RuntimeError(f"Generation finished without an image (status={current.status})")
            return file_id, conversation_id, prompt
        await asyncio.sleep(POLL_INTERVAL_S)
    raise TimeoutError(f"Generation did not finish within {GENERATION_TIMEOUT_S}s")

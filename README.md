# Character Consistency Assistant

A Mistral Studio app that keeps one character recognizable across any art style,
scene, environment, and outfit.

## How it works

1. **Register a character** — upload a single reference image (photo, sketch, render).
2. **Character bible** — a vision model analyzes the reference image and writes a
   structured, reusable description (face, eyes, hair, proportions, distinguishing
   marks, palette), stored next to the image and editable by you.
3. **Request a scene** — choose art style, environment, pose, clothing, mood.
4. **Generate** — the app composes `character bible + scene + style` into a prompt and
   calls an agent with the built-in image generation tool; the reference image can be
   attached for maximum likeness (hybrid mode).
5. **Gallery & sync** — results are stored per character with the exact prompt used,
   and can be synced to a Google Drive folder.

## Stack

Mistral App (tanstack-start frontend, FastAPI backend, managed Postgres) with an
Agents SDK agent (`image_generation` + `edit_image` tools) behind it, and the
Google Drive connector for optional sync.

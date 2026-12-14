/** Typed calls to the character API (same origin; the gateway adds the session). */

export interface Character {
  id: string;
  name: string;
  notes: string;
  bible: string;
  reference_file_id: string;
  image_url: string;
  created_at: string;
  updated_at: string;
}

export interface Generation {
  id: string;
  character_id: string;
  style: string;
  scene: string;
  clothing: string;
  pose: string;
  mood: string;
  lighting: string;
  mode: string;
  full_prompt: string;
  image_file_id: string;
  image_url: string;
  conversation_id: string;
  created_at: string;
}

export interface GenerationRequest {
  style: string;
  scene: string;
  clothing: string;
  pose: string;
  mood: string;
  lighting: string;
  mode: "hybrid" | "bible_only";
}

async function unwrap<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const body = await response.json();
      if (body?.detail) detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      // keep the status line
    }
    throw new Error(detail);
  }
  return (await response.json()) as T;
}

export async function listCharacters(): Promise<Character[]> {
  return unwrap<Character[]>(await fetch("/api/characters"));
}

export async function getCharacter(id: string): Promise<Character> {
  return unwrap<Character>(await fetch(`/api/characters/${id}`));
}

export async function createCharacter(input: {
  name: string;
  notes: string;
  image: File;
}): Promise<Character> {
  const form = new FormData();
  form.append("name", input.name);
  form.append("notes", input.notes);
  form.append("image", input.image);
  return unwrap<Character>(await fetch("/api/characters", { method: "POST", body: form }));
}

export async function updateCharacter(
  id: string,
  patch: { name?: string; notes?: string; bible?: string },
): Promise<Character> {
  return unwrap<Character>(
    await fetch(`/api/characters/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(patch),
    }),
  );
}

export async function regenerateBible(id: string): Promise<Character> {
  return unwrap<Character>(await fetch(`/api/characters/${id}/regenerate-bible`, { method: "POST" }));
}

export async function listGenerations(characterId: string): Promise<Generation[]> {
  return unwrap<Generation[]>(await fetch(`/api/characters/${characterId}/generations`));
}

export async function createGeneration(
  characterId: string,
  request: GenerationRequest,
): Promise<Generation> {
  return unwrap<Generation>(
    await fetch(`/api/characters/${characterId}/generations`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    }),
  );
}

export function generationImageUrl(generationId: string): string {
  return `/api/images/${generationId}/image`;
}

export function characterImageUrl(characterId: string): string {
  return `/api/characters/${characterId}/image`;
}

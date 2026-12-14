import { Link, createFileRoute } from "@tanstack/react-router";
import { useCallback, useEffect, useState } from "react";

import {
  type Character,
  type Generation,
  type GenerationRequest,
  characterImageUrl,
  createGeneration,
  getCharacter,
  listGenerations,
  regenerateBible,
  updateCharacter,
  generationImageUrl,
} from "../../api/characters";

const EMPTY_REQUEST: GenerationRequest = {
  style: "",
  scene: "",
  clothing: "",
  pose: "",
  mood: "",
  lighting: "",
  mode: "hybrid",
};

const CharacterDetail = () => {
  const { characterId } = Route.useParams();
  const [character, setCharacter] = useState<Character | null>(null);
  const [generations, setGenerations] = useState<Generation[]>([]);
  const [bible, setBible] = useState("");
  const [request, setRequest] = useState<GenerationRequest>(EMPTY_REQUEST);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(async () => {
    const [c, g] = await Promise.all([getCharacter(characterId), listGenerations(characterId)]);
    setCharacter(c);
    setBible(c.bible);
    setGenerations(g);
  }, [characterId]);

  useEffect(() => {
    reload().catch((e) => setError(String(e)));
  }, [reload]);

  const saveBible = async () => {
    if (!character) return;
    try {
      setCharacter(await updateCharacter(character.id, { bible }));
    } catch (e) {
      setError(String(e));
    }
  };

  const regenerate = async () => {
    setBusy(true);
    try {
      const c = await regenerateBible(characterId);
      setCharacter(c);
      setBible(c.bible);
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  };

  const generate = async () => {
    setBusy(true);
    setError(null);
    try {
      await createGeneration(characterId, request);
      setRequest(EMPTY_REQUEST);
      setGenerations(await listGenerations(characterId));
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  };

  if (!character) {
    return (
      <main className="mx-auto max-w-4xl p-8">
        {error ? <p className="text-sm text-red-600">{error}</p> : <p>Loading…</p>}
      </main>
    );
  }

  return (
    <main className="mx-auto flex min-h-full max-w-4xl flex-col gap-6 p-8">
      <header className="flex items-center gap-4">
        <Link to="/" className="text-sm text-blue-600 hover:underline">
          ← Characters
        </Link>
        <h1 className="text-2xl font-semibold">{character.name}</h1>
      </header>
      {error && <p className="text-sm text-red-600">{error}</p>}

      <section className="grid gap-6 sm:grid-cols-2">
        <div className="flex flex-col gap-2">
          <h2 className="font-medium">Reference image</h2>
          <img
            src={characterImageUrl(character.id)}
            alt={character.name}
            className="w-full rounded border object-cover"
          />
        </div>
        <div className="flex flex-col gap-2">
          <div className="flex items-center justify-between">
            <h2 className="font-medium">Character bible</h2>
            <button
              onClick={regenerate}
              disabled={busy}
              className="rounded border px-2 py-1 text-xs hover:bg-gray-100 disabled:opacity-50"
            >
              Re-derive from image
            </button>
          </div>
          <textarea
            className="min-h-48 rounded border px-3 py-2 font-mono text-xs"
            value={bible}
            onChange={(e) => setBible(e.target.value)}
          />
          <button
            onClick={saveBible}
            className="self-start rounded bg-blue-600 px-3 py-1 text-sm text-white hover:bg-blue-700"
          >
            Save bible
          </button>
        </div>
      </section>

      <section className="flex flex-col gap-2 rounded border p-4">
        <h2 className="font-medium">Generate a new scene</h2>
        <div className="grid gap-2 sm:grid-cols-3">
          {(
            [
              ["style", "Art style", "e.g. watercolor, anime, oil painting, pixel art"],
              ["scene", "Scene / environment", "e.g. rainy Tokyo street at night"],
              ["clothing", "Clothing / outfit", "e.g. red trench coat, silver armor"],
              ["pose", "Pose / action", "e.g. looking over shoulder, running"],
              ["mood", "Mood", "e.g. determined, melancholic"],
              ["lighting", "Lighting", "e.g. golden hour, neon rim light"],
            ] as const
          ).map(([key, label, placeholder]) => (
            <label key={key} className="flex flex-col gap-1 text-xs font-medium">
              {label}
              <input
                className="rounded border px-2 py-1"
                value={request[key]}
                placeholder={placeholder}
                onChange={(e) => setRequest({ ...request, [key]: e.target.value })}
              />
            </label>
          ))}
        </div>
        <label className="flex items-center gap-2 text-sm">
          Likeness mode
          <select
            className="rounded border px-2 py-1"
            value={request.mode}
            onChange={(e) => setRequest({ ...request, mode: e.target.value as GenerationRequest["mode"] })}
          >
            <option value="hybrid">Hybrid (bible + reference image)</option>
            <option value="bible_only">Bible text only</option>
          </select>
        </label>
        <button
          onClick={generate}
          disabled={busy}
          className="self-start rounded bg-blue-600 px-4 py-2 text-white hover:bg-blue-700 disabled:opacity-50"
        >
          {busy ? "Generating…" : "Generate"}
        </button>
      </section>

      <section className="flex flex-col gap-2">
        <h2 className="font-medium">Gallery ({generations.length})</h2>
        {generations.length === 0 && <p className="text-sm text-gray-500">No generations yet.</p>}
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3">
          {generations.map((g) => (
            <figure key={g.id} className="rounded border p-2">
              <img
                src={generationImageUrl(g.id)}
                alt={g.style || "generation"}
                className="aspect-square w-full rounded object-cover"
              />
              <figcaption className="mt-1 text-xs text-gray-600">
                {[g.style, g.scene, g.clothing].filter(Boolean).join(" · ") || "—"}
              </figcaption>
            </figure>
          ))}
        </div>
      </section>
    </main>
  );
};

export const Route = createFileRoute("/characters/$characterId")({
  component: CharacterDetail,
});

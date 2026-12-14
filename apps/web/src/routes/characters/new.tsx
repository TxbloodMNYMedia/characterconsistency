import { Link, createFileRoute, useNavigate } from "@tanstack/react-router";
import { useState } from "react";

import { createCharacter } from "../../api/characters";

const NewCharacter = () => {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [notes, setNotes] = useState("");
  const [image, setImage] = useState<File | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submit = async () => {
    if (!name.trim() || !image) {
      setError("A name and a reference image are required.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const character = await createCharacter({ name: name.trim(), notes, image });
      navigate({ to: "/characters/$characterId", params: { characterId: character.id } });
    } catch (e) {
      setError(String(e));
      setBusy(false);
    }
  };

  return (
    <main className="mx-auto flex min-h-full max-w-xl flex-col gap-4 p-8">
      <header className="flex items-center gap-4">
        <Link to="/" className="text-sm text-blue-600 hover:underline">
          ← Characters
        </Link>
        <h1 className="text-2xl font-semibold">Register a character</h1>
      </header>
      <p className="text-sm text-gray-600">
        Upload one reference image (photo, sketch, render). A vision model derives the character
        bible that keeps them consistent in every later generation.
      </p>
      <label className="flex flex-col gap-1 text-sm font-medium">
        Name
        <input
          className="rounded border px-3 py-2"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="e.g. Captain Ilya"
        />
      </label>
      <label className="flex flex-col gap-1 text-sm font-medium">
        Notes (optional)
        <textarea
          className="rounded border px-3 py-2"
          rows={3}
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="Anything the bible should always remember"
        />
      </label>
      <label className="flex flex-col gap-1 text-sm font-medium">
        Reference image
        <input
          type="file"
          accept="image/png,image/jpeg,image/webp,image/gif"
          onChange={(e) => setImage(e.target.files?.[0] ?? null)}
        />
      </label>
      {image && (
        <img
          src={URL.createObjectURL(image)}
          alt="preview"
          className="w-40 rounded border object-cover"
        />
      )}
      {error && <p className="text-sm text-red-600">{error}</p>}
      <button
        onClick={submit}
        disabled={busy}
        className="rounded bg-blue-600 px-4 py-2 text-white hover:bg-blue-700 disabled:opacity-50"
      >
        {busy ? "Analyzing reference image…" : "Register character"}
      </button>
    </main>
  );
};

export const Route = createFileRoute("/characters/new")({
  component: NewCharacter,
});

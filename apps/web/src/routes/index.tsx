import { Link, createFileRoute } from "@tanstack/react-router";
import { useEffect, useState } from "react";

import { type Character, characterImageUrl, listCharacters } from "../api/characters";

const Home = () => {
  const [characters, setCharacters] = useState<Character[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listCharacters().then(setCharacters).catch((e) => setError(String(e)));
  }, []);

  return (
    <main className="mx-auto flex min-h-full max-w-3xl flex-col gap-4 p-8">
      <header className="flex items-center justify-between">
        <h1 className="text-3xl font-semibold">Character Consistency Assistant</h1>
        <Link
          to="/characters/new"
          className="rounded bg-blue-600 px-4 py-2 text-white hover:bg-blue-700"
        >
          New character
        </Link>
      </header>
      <p className="text-sm text-gray-600">
        Register a character from one reference image, then generate them in any art style, scene,
        or outfit while their features stay the same.
      </p>
      {error && <p className="text-sm text-red-600">{error}</p>}
      {characters === null && !error && <p className="text-sm text-gray-500">Loading…</p>}
      {characters?.length === 0 && (
        <p className="text-sm text-gray-500">No characters yet. Register your first one.</p>
      )}
      <ul className="grid grid-cols-2 gap-4 sm:grid-cols-3">
        {characters?.map((character) => (
          <li key={character.id}>
            <Link
              to="/characters/$characterId"
              params={{ characterId: character.id }}
              className="block rounded border p-2 hover:border-blue-500"
            >
              <img
                src={characterImageUrl(character.id)}
                alt={character.name}
                className="aspect-square w-full rounded object-cover"
              />
              <p className="mt-1 truncate text-sm font-medium">{character.name}</p>
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
};

export const Route = createFileRoute("/")({
  component: Home,
});

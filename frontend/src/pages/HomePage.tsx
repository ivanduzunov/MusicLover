import { useState } from "react";
import type { FormEvent } from "react";
import { useAuth } from "../context/AuthContext";
import { addToMyArtists, searchArtists } from "../services/artists";
import type { ArtistSearchItem } from "../types/models";

export function HomePage() {
  const { user } = useAuth();
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<ArtistSearchItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const onSearch = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!query.trim()) {
      setMessage("Type artist name to search.");
      return;
    }

    setIsLoading(true);
    setMessage(null);
    try {
      const items = await searchArtists(query.trim());
      setResults(items);
      if (!items.length) {
        setMessage("No artists found.");
      }
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Search failed");
    } finally {
      setIsLoading(false);
    }
  };

  const onAdd = async (item: ArtistSearchItem) => {
    try {
      await addToMyArtists(item);
      setMessage(`${item.name} added to My Artists.`);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Failed to add artist");
    }
  };

  return (
    <div className="stack-xl">
      <section className="hero-panel">
        <p className="eyebrow">Music explorer</p>
        <h1>Discover artists, albums, tracks, and live setlists in one place.</h1>
        <p>
          MusicLover combines Last.fm and setlist.fm data so you can search artists, save favorites,
          and quickly jump into top albums or latest concert setlists.
        </p>
      </section>

      {user && (
        <section className="card stack-md">
          <h2>Search artists</h2>
          <form onSubmit={onSearch} className="search-row">
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search by artist name..."
            />
            <button type="submit" className="button">
              {isLoading ? "Searching..." : "Search"}
            </button>
          </form>

          {message && <p className="status-msg">{message}</p>}

          <div className="result-grid">
            {results.map((item) => (
              <article className="artist-card" key={`${item.name}-${item.lastfm_mbid || "none"}`}>
                <img
                  src={item.image_url || "https://placehold.co/320x320?text=No+Art"}
                  alt={item.name}
                  loading="lazy"
                />
                <div className="stack-sm">
                  <h3>{item.name}</h3>
                  <p>Listeners: {item.listeners || "N/A"}</p>
                  <button type="button" className="button secondary" onClick={() => onAdd(item)}>
                    Add to My Artists
                  </button>
                </div>
              </article>
            ))}
          </div>
        </section>
      )}

      {!user && (
        <section className="card">
          <h2>Login to start</h2>
          <p>
            Use the Login button in the top-right corner to search artists, save favorites to your
            account, and browse their top albums and recent setlists.
          </p>
        </section>
      )}
    </div>
  );
}

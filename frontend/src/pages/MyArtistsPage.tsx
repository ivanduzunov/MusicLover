import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { deleteMyArtist, listMyArtists } from "../services/artists";
import type { SavedArtist } from "../types/models";

export function MyArtistsPage() {
  const [items, setItems] = useState<SavedArtist[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadArtists = async () => {
    setIsLoading(true);
    setError(null);
    try {
      setItems(await listMyArtists());
    } catch (fetchError) {
      setError(fetchError instanceof Error ? fetchError.message : "Failed to load artists");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadArtists();
  }, []);

  const onDelete = async (id: number) => {
    try {
      await deleteMyArtist(id);
      setItems((current) => current.filter((item) => item.id !== id));
    } catch (deleteError) {
      setError(deleteError instanceof Error ? deleteError.message : "Failed to delete artist");
    }
  };

  if (isLoading) {
    return <p>Loading your artists...</p>;
  }

  return (
    <section className="stack-md">
      <h1>My Artists</h1>
      {error && <p className="status-msg error">{error}</p>}
      {!items.length && <p>No artists saved yet. Search from home and add artists first.</p>}

      <div className="list-table">
        {items.map((item) => (
          <article key={item.id} className="list-row">
            <div className="list-main">
              <img src={item.image_url || "https://placehold.co/80x80?text=Artist"} alt={item.artist_name} />
              <div>
                <h3>{item.artist_name}</h3>
                <p>Listeners: {item.listeners || "N/A"}</p>
              </div>
            </div>
            <div className="list-actions">
              <Link to={`/my-artists/${item.id}/albums`} className="button secondary">
                Albums
              </Link>
              <Link to={`/my-artists/${item.id}/setlists`} className="button secondary">
                Setlists
              </Link>
              <button type="button" className="button ghost" onClick={() => onDelete(item.id)}>
                Remove
              </button>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

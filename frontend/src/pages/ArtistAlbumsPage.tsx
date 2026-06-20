import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getMyArtistAlbums } from "../services/artists";
import type { AlbumItem } from "../types/models";

export function ArtistAlbumsPage() {
  const { artistId } = useParams();
  const [artistName, setArtistName] = useState("");
  const [items, setItems] = useState<AlbumItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!artistId) {
      setError("Artist id is missing");
      setIsLoading(false);
      return;
    }

    getMyArtistAlbums(Number(artistId))
      .then((data) => {
        setArtistName(data.artist);
        setItems(data.items);
      })
      .catch((fetchError) => {
        setError(fetchError instanceof Error ? fetchError.message : "Failed to load albums");
      })
      .finally(() => setIsLoading(false));
  }, [artistId]);

  if (isLoading) {
    return <p>Loading albums...</p>;
  }

  return (
    <section className="stack-md">
      <Link to="/my-artists" className="link-btn inline-link">
        Back to My Artists
      </Link>
      <h1>{artistName} - Top Albums</h1>
      {error && <p className="status-msg error">{error}</p>}
      {!items.length && !error && <p>No albums found.</p>}

      <div className="result-grid">
        {items.map((item) => (
          <article className="artist-card" key={`${item.name}-${item.url || "x"}`}>
            <img
              src={item.image_url || "https://placehold.co/320x320?text=Album"}
              alt={item.name}
              loading="lazy"
            />
            <div className="stack-sm">
              <h3>{item.name}</h3>
              <p>Playcount: {item.playcount || "N/A"}</p>
              {item.url && (
                <a href={item.url} target="_blank" rel="noreferrer" className="link-btn inline-link">
                  Open on Last.fm
                </a>
              )}
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

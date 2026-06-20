import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getMyArtistSetlists } from "../services/artists";
import type { SetlistItem } from "../types/models";

export function ArtistSetlistsPage() {
  const { artistId } = useParams();
  const [artistName, setArtistName] = useState("");
  const [items, setItems] = useState<SetlistItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!artistId) {
      setError("Artist id is missing");
      setIsLoading(false);
      return;
    }

    getMyArtistSetlists(Number(artistId))
      .then((data) => {
        setArtistName(data.artist);
        setItems(data.items);
      })
      .catch((fetchError) => {
        setError(fetchError instanceof Error ? fetchError.message : "Failed to load setlists");
      })
      .finally(() => setIsLoading(false));
  }, [artistId]);

  if (isLoading) {
    return <p>Loading setlists...</p>;
  }

  return (
    <section className="stack-md">
      <Link to="/my-artists" className="link-btn inline-link">
        Back to My Artists
      </Link>
      <h1>{artistName} - Latest 20 Setlists</h1>
      {error && <p className="status-msg error">{error}</p>}
      {!items.length && !error && <p>No setlists found.</p>}

      <div className="list-table">
        {items.map((item) => (
          <article className="list-row" key={item.id}>
            <div className="stack-sm">
              <h3>{item.event_date || "Unknown date"}</h3>
              <p>
                {item.venue_name || "Unknown venue"} - {item.city || "Unknown city"}, {item.country || "Unknown country"}
              </p>
              {item.tour && <p>Tour: {item.tour}</p>}
            </div>
            {item.url && (
              <a href={item.url} target="_blank" rel="noreferrer" className="button secondary">
                Open setlist
              </a>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}

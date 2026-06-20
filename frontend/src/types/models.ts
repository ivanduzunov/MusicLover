export interface User {
  id: number;
  username: string;
  email: string;
}

export interface ArtistSearchItem {
  name: string;
  lastfm_mbid?: string | null;
  setlistfm_mbid?: string | null;
  url?: string;
  listeners?: string;
  image_url?: string | null;
}

export interface SavedArtist {
  id: number;
  artist_name: string;
  lastfm_mbid?: string | null;
  setlistfm_mbid?: string | null;
  image_url?: string | null;
  listeners?: string | null;
  created_at: string;
}

export interface AlbumItem {
  name: string;
  playcount?: string;
  url?: string;
  image_url?: string | null;
  artist?: string;
}

export interface SetlistItem {
  id: string;
  event_date?: string;
  tour?: string | null;
  url?: string;
  venue_name?: string;
  city?: string;
  country?: string;
}

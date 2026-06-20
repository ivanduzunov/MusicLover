import { apiRequest } from "./api";
import type { AlbumItem, ArtistSearchItem, SavedArtist, SetlistItem } from "../types/models";

export async function searchArtists(query: string): Promise<ArtistSearchItem[]> {
  const params = new URLSearchParams({ q: query, limit: "20" });
  const data = await apiRequest<{ items: ArtistSearchItem[] }>(`/api/artists/search?${params.toString()}`);
  return data.items;
}

export async function addToMyArtists(item: ArtistSearchItem): Promise<SavedArtist> {
  return apiRequest<SavedArtist>("/api/my-artists", {
    method: "POST",
    body: JSON.stringify({
      artist_name: item.name,
      lastfm_mbid: item.lastfm_mbid,
      setlistfm_mbid: item.setlistfm_mbid,
      image_url: item.image_url,
      listeners: item.listeners,
    }),
  });
}

export async function listMyArtists(): Promise<SavedArtist[]> {
  const data = await apiRequest<{ items: SavedArtist[] }>("/api/my-artists");
  return data.items;
}

export async function deleteMyArtist(id: number): Promise<void> {
  await apiRequest<{ message: string }>(`/api/my-artists/${id}`, {
    method: "DELETE",
  });
}

export async function getMyArtistAlbums(id: number): Promise<{ artist: string; items: AlbumItem[] }> {
  return apiRequest<{ artist: string; items: AlbumItem[] }>(`/api/my-artists/${id}/albums`);
}

export async function getMyArtistSetlists(id: number): Promise<{ artist: string; items: SetlistItem[] }> {
  return apiRequest<{ artist: string; items: SetlistItem[] }>(`/api/my-artists/${id}/setlists`);
}

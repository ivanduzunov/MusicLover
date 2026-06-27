import { describe, expect, it, vi } from "vitest";
import { addToMyArtists, deleteMyArtist, getMyArtistAlbums, getMyArtistSetlists, listMyArtists, searchArtists } from "./artists";

const apiRequestMock = vi.hoisted(() => vi.fn());

vi.mock("./api", () => ({
  apiRequest: apiRequestMock,
}));

describe("artists service", () => {
  it("searchArtists sends query and returns items", async () => {
    apiRequestMock.mockResolvedValueOnce({ items: [{ name: "Muse" }] });

    const result = await searchArtists("Muse");

    expect(result).toEqual([{ name: "Muse" }]);
    expect(apiRequestMock).toHaveBeenCalledWith("/api/artists/search?q=Muse&limit=20");
  });

  it("addToMyArtists maps payload fields correctly", async () => {
    const item = {
      name: "Pink Floyd",
      lastfm_mbid: "a",
      setlistfm_mbid: "b",
      image_url: "img",
      listeners: "100",
    };
    apiRequestMock.mockResolvedValueOnce({ id: 1, artist_name: "Pink Floyd" });

    await addToMyArtists(item);

    expect(apiRequestMock).toHaveBeenCalledWith("/api/my-artists", {
      method: "POST",
      body: JSON.stringify({
        artist_name: "Pink Floyd",
        lastfm_mbid: "a",
        setlistfm_mbid: "b",
        image_url: "img",
        listeners: "100",
      }),
    });
  });

  it("listMyArtists returns empty array corner case", async () => {
    apiRequestMock.mockResolvedValueOnce({ items: [] });

    await expect(listMyArtists()).resolves.toEqual([]);
  });

  it("deleteMyArtist sends DELETE request", async () => {
    apiRequestMock.mockResolvedValueOnce({ message: "deleted" });

    await deleteMyArtist(42);

    expect(apiRequestMock).toHaveBeenCalledWith("/api/my-artists/42", { method: "DELETE" });
  });

  it("getMyArtistAlbums returns upstream response", async () => {
    const payload = { artist: "Metallica", items: [{ name: "Master of Puppets" }] };
    apiRequestMock.mockResolvedValueOnce(payload);

    await expect(getMyArtistAlbums(2)).resolves.toEqual(payload);
    expect(apiRequestMock).toHaveBeenCalledWith("/api/my-artists/2/albums");
  });

  it("getMyArtistSetlists propagates request failures", async () => {
    apiRequestMock.mockRejectedValueOnce(new Error("setlist.fm timeout"));

    await expect(getMyArtistSetlists(5)).rejects.toThrow("setlist.fm timeout");
  });
});

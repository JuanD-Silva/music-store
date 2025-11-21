import React, { useEffect, useState } from "react";
import type { Track } from "../types";
import { fetchTracks } from "../api";

interface Props {
  onAddToCart: (track: Track) => void;
}

const TrackList: React.FC<Props> = ({ onAddToCart }) => {
  const [tracks, setTracks] = useState<Track[]>([]);
  const [search, setSearch] = useState("");

  useEffect(() => {
    fetchTracks(search).then(setTracks).catch(console.error);
  }, [search]);

  return (
    <div>
      <h2>Catálogo de Canciones</h2>
      <input
        placeholder="Buscar canción..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
      />
      <ul>
        {tracks.map((t) => (
          <li key={t.track_id}>
            <strong>{t.name}</strong>{" "}
            {t.composer && <span>({t.composer})</span>} - ${t.unit_price}
            <button onClick={() => onAddToCart(t)} style={{ marginLeft: 8 }}>
              Agregar
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default TrackList;

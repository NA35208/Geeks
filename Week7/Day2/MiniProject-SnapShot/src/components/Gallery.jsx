import { useEffect, useState } from 'react';
import { fetchPhotos } from '../api/pexels.js';

export default function Gallery({ query, title }) {
  const [photos, setPhotos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [perPage, setPerPage] = useState(30);
  const [page, setPage] = useState(1);

  useEffect(() => {
    setPage(1);
  }, [query]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError('');

    fetchPhotos(query, perPage, page)
      .then((res) => {
        if (!cancelled) {
          setPhotos(res.photos);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err.message || 'Unable to load images');
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [query, perPage, page]);

  return (
    <section className="gallery-section">
      <div className="gallery-toolbar">
        <h2>{title} Pictures</h2>
        <div className="pagination-controls">
          <label>
            Per page:
            <select value={perPage} onChange={(e) => { setPerPage(Number(e.target.value)); setPage(1); }}>
              <option value={10}>10</option>
              <option value={20}>20</option>
              <option value={30}>30</option>
            </select>
          </label>
          <button type="button" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1}>
            Prev
          </button>
          <span>Page {page}</span>
          <button type="button" onClick={() => setPage((p) => p + 1)} disabled={photos.length < perPage}>
            Next
          </button>
        </div>
      </div>

      {loading && <div className="status-msg">Loading...</div>}
      {error && <div className="status-msg error">{error}</div>}
      {!loading && !error && photos.length === 0 && <div className="status-msg">No Images Found</div>}

      <div className="photo-grid">
        {photos.map((photo) => (
          <div className="photo-card" key={photo.id}>
            <img src={photo.src.medium} alt={photo.alt || query} loading="lazy" />
          </div>
        ))}
      </div>
    </section>
  );
}

const PEXELS_API_KEY = import.meta.env.VITE_PEXELS_API_KEY || '';

function buildFallbackPhotos(query, perPage, page) {
  const total = 30;
  const start = (page - 1) * perPage;
  const items = [];
  for (let i = 0; i < total; i += 1) {
    const seed = encodeURIComponent(`${query}-${i + 1}`);
    items.push({
      id: `${query}-${i + 1}`,
      alt: `${query} photo ${i + 1}`,
      src: {
        medium: `https://picsum.photos/seed/${seed}/400/300`
      }
    });
  }
  return {
    photos: items.slice(start, start + perPage),
    totalResults: total
  };
}

export async function fetchPhotos(query, perPage = 30, page = 1) {
  const apiKey = PEXELS_API_KEY || localStorage.getItem('pexels_api_key') || '';
  if (!apiKey) {
    return buildFallbackPhotos(query, perPage, page);
  }

  const url = `https://api.pexels.com/v1/search?query=${encodeURIComponent(query)}&per_page=${perPage}&page=${page}`;
  const response = await fetch(url, {
    headers: {
      Authorization: apiKey
    }
  });

  if (!response.ok) {
    throw new Error(`Pexels API error (${response.status})`);
  }

  const data = await response.json();
  return {
    photos: data.photos || [],
    totalResults: data.total_results || (data.photos ? data.photos.length : 0)
  };
}

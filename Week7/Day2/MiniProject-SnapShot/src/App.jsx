import { Navigate, Route, Routes, useParams } from 'react-router-dom';
import Navbar from './components/Navbar.jsx';
import Gallery from './components/Gallery.jsx';

function SearchPage() {
  const { query } = useParams();
  const decoded = decodeURIComponent(query || 'nature');
  return <Gallery query={decoded} title={decoded} />;
}

export default function App() {
  return (
    <div className="app-container">
      <Navbar />
      <main>
        <Routes>
          <Route path="/" element={<Navigate to="/mountain" replace />} />
          <Route path="/mountain" element={<Gallery query="mountain" title="Mountain" />} />
          <Route path="/beaches" element={<Gallery query="beach" title="Beaches" />} />
          <Route path="/birds" element={<Gallery query="birds" title="Birds" />} />
          <Route path="/food" element={<Gallery query="food" title="Food" />} />
          <Route path="/search/:query" element={<SearchPage />} />
          <Route path="*" element={<Navigate to="/mountain" replace />} />
        </Routes>
      </main>
    </div>
  );
}

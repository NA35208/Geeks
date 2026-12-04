import { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';

const CATEGORIES = [
  { label: 'Mountain', path: '/mountain' },
  { label: 'Beaches', path: '/beaches' },
  { label: 'Birds', path: '/birds' },
  { label: 'Food', path: '/food' }
];

export default function Navbar() {
  const [searchTerm, setSearchTerm] = useState('');
  const navigate = useNavigate();

  const handleSubmit = (e) => {
    e.preventDefault();
    const cleaned = searchTerm.trim();
    if (!cleaned) return;
    navigate(`/search/${encodeURIComponent(cleaned)}`);
  };

  return (
    <header className="header">
      <h1 className="brand">SnapShot</h1>
      <form className="search-form" onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Search..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
        <button type="submit" disabled={!searchTerm.trim()}>
          Search
        </button>
      </form>
      <nav className="category-nav">
        {CATEGORIES.map((cat) => (
          <NavLink
            key={cat.path}
            to={cat.path}
            className={({ isActive }) => (isActive ? 'cat-link active' : 'cat-link')}
          >
            {cat.label}
          </NavLink>
        ))}
      </nav>
    </header>
  );
}

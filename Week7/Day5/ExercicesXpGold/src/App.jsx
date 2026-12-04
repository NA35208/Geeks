import PostFetch from './components/PostFetch.jsx';
import PostAxios from './components/PostAxios.jsx';

export default function App() {
  return (
    <div style={{ padding: '2rem', fontFamily: 'sans-serif' }}>
      <PostFetch />
      <PostAxios />
    </div>
  );
}

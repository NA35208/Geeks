import UsersList from './UsersList.jsx';
import PostList from './PostList.jsx';

export default function App() {
  return (
    <div style={{ padding: '2rem', fontFamily: 'sans-serif', maxWidth: '800px', margin: '0 auto' }}>
      <UsersList />
      <PostList />
    </div>
  );
}

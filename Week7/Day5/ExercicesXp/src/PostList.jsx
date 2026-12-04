import posts from './posts.json';

export default function PostList() {
  return (
    <div className="my-4">
      <h2>Hi This is a Title</h2>
      {posts.map((post) => (
        <div key={post.id} className="mb-3">
          <h3>{post.title}</h3>
          <p>{post.content}</p>
        </div>
      ))}
    </div>
  );
}

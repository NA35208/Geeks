import React, { Component } from 'react';

class PostList extends Component {
  constructor(props) {
    super(props);
    this.state = {
      posts: [],
      errorMsg: ''
    };
  }

  componentDidMount() {
    fetch('https://jsonplaceholder.typicode.com/posts')
      .then((res) => {
        if (!res.ok) {
          throw new Error('Failed to fetch posts');
        }
        return res.json();
      })
      .then((posts) => this.setState({ posts }))
      .catch(() => this.setState({ errorMsg: 'Error retrieving data' }));
  }

  render() {
    const { posts, errorMsg } = this.state;
    return (
      <div>
        <h2>List of Posts</h2>
        {errorMsg && <p style={{ color: 'red' }}>{errorMsg}</p>}
        {posts.length > 0 &&
          posts.map((post) => (
            <div
              key={post.id}
              style={{
                border: '1px solid #e2e8f0',
                borderRadius: '6px',
                padding: '0.75rem 1rem',
                marginBottom: '0.75rem'
              }}
            >
              <strong>ID: {post.id}</strong>
              <h3>{post.title}</h3>
              <p>{post.body}</p>
            </div>
          ))}
      </div>
    );
  }
}

export default PostList;

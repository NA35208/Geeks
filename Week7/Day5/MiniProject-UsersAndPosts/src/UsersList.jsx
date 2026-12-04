import React, { Component } from 'react';

class UsersList extends Component {
  constructor(props) {
    super(props);
    this.state = {
      users: [],
      isLoaded: false
    };
  }

  componentDidMount() {
    fetch('https://jsonplaceholder.typicode.com/users')
      .then((res) => res.json())
      .then((users) => this.setState({ users, isLoaded: true }))
      .catch(() => this.setState({ isLoaded: true }));
  }

  render() {
    const { users, isLoaded } = this.state;
    if (!isLoaded) {
      return <div>Loading...</div>;
    }

    return (
      <div style={{ marginBottom: '2rem' }}>
        <h2>Users List</h2>
        {users.map((user) => (
          <div
            key={user.id}
            style={{
              border: '1px solid #cbd5e1',
              borderRadius: '6px',
              padding: '0.75rem 1rem',
              marginBottom: '0.6rem',
              background: '#f8fafc'
            }}
          >
            <div><strong>ID:</strong> {user.id}</div>
            <div><strong>Name:</strong> {user.name}</div>
            <div><strong>Username:</strong> {user.username}</div>
            <div><strong>Email:</strong> {user.email}</div>
            <div><strong>City:</strong> {user.address?.city}</div>
          </div>
        ))}
      </div>
    );
  }
}

export default UsersList;

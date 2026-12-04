import React, { Component } from 'react';

class PostFetch extends Component {
  constructor(props) {
    super(props);
    this.state = {
      user: '',
      email: ''
    };
  }

  handleChange = (e) => {
    this.setState({ [e.target.name]: e.target.value });
  };

  handleSubmit = async (e) => {
    e.preventDefault();
    const { user, email } = this.state;
    try {
      const response = await fetch('https://jsonplaceholder.typicode.com/users/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ user, email })
      });
      const data = await response.json();
      console.log(data);
    } catch (err) {
      console.error(err);
    }
  };

  render() {
    const { user, email } = this.state;
    return (
      <form onSubmit={this.handleSubmit} style={{ marginBottom: '2rem' }}>
        <h2>Exercise 1: POST JSON Data (Fetch)</h2>
        <div>
          <input
            type="text"
            name="user"
            placeholder="User"
            value={user}
            onChange={this.handleChange}
          />
        </div>
        <div>
          <input
            type="email"
            name="email"
            placeholder="Email"
            value={email}
            onChange={this.handleChange}
          />
        </div>
        <button type="submit">Add User</button>
      </form>
    );
  }
}

export default PostFetch;

import React, { Component } from 'react';
import axios from 'axios';

class PostAxios extends Component {
  constructor(props) {
    super(props);
    this.state = {
      userId: '',
      title: '',
      body: ''
    };
  }

  handleChange = (e) => {
    this.setState({ [e.target.name]: e.target.value });
  };

  handleSubmit = async (e) => {
    e.preventDefault();
    const { userId, title, body } = this.state;
    try {
      const response = await axios.post('https://jsonplaceholder.typicode.com/posts', {
        userId,
        title,
        body
      });
      console.log(response.data);
    } catch (err) {
      console.error(err);
    }
  };

  render() {
    const { userId, title, body } = this.state;
    return (
      <form onSubmit={this.handleSubmit}>
        <h2>Exercise 2: POST JSON Data (Axios)</h2>
        <div>
          <input
            type="text"
            name="userId"
            placeholder="User ID"
            value={userId}
            onChange={this.handleChange}
          />
        </div>
        <div>
          <input
            type="text"
            name="title"
            placeholder="Title"
            value={title}
            onChange={this.handleChange}
          />
        </div>
        <div>
          <input
            type="text"
            name="body"
            placeholder="Body"
            value={body}
            onChange={this.handleChange}
          />
        </div>
        <button type="submit">Submit</button>
      </form>
    );
  }
}

export default PostAxios;

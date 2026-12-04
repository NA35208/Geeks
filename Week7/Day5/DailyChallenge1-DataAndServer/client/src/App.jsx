import React, { Component } from 'react';

class App extends Component {
  constructor(props) {
    super(props);
    this.state = {
      helloMessage: '',
      post: '',
      responseToPost: ''
    };
  }

  async componentDidMount() {
    try {
      const response = await fetch('/api/hello');
      const text = await response.text();
      this.setState({ helloMessage: text });
    } catch (err) {
      console.error(err);
    }
  }

  handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const response = await fetch('/api/world', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ post: this.state.post })
      });
      const body = await response.text();
      this.setState({ responseToPost: body });
    } catch (err) {
      console.error(err);
    }
  };

  render() {
    return (
      <div style={{ padding: '2rem', fontFamily: 'sans-serif', textAlign: 'center' }}>
        <h1>{this.state.helloMessage}</h1>
        <h3>Post to Server:</h3>
        <form onSubmit={this.handleSubmit}>
          <input
            type="text"
            value={this.state.post}
            onChange={(e) => this.setState({ post: e.target.value })}
            style={{ padding: '0.5rem', marginRight: '0.5rem' }}
          />
          <button type="submit" style={{ padding: '0.5rem 1rem' }}>
            Submit
          </button>
        </form>
        {this.state.responseToPost && <p>{this.state.responseToPost}</p>}
      </div>
    );
  }
}

export default App;

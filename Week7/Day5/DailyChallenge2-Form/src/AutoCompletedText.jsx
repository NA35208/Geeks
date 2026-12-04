import React, { Component } from 'react';
import countries from './countries.js';

class AutoCompletedText extends Component {
  constructor(props) {
    super(props);
    this.state = {
      suggestions: [],
      text: ''
    };
  }

  onTextChanged = (e) => {
    const value = e.target.value;
    let suggestions = [];
    if (value.length > 0) {
      const regex = new RegExp(`^${value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`, 'i');
      suggestions = countries.sort().filter((v) => regex.test(v));
    }
    this.setState({ suggestions, text: value });
  };

  suggestionSelected = (value) => {
    this.setState({
      text: value,
      suggestions: []
    });
  };

  render() {
    const { text, suggestions } = this.state;
    return (
      <div className="autocomplete-box">
        <h2>Auto Completed</h2>
        <input
          type="text"
          value={text}
          onChange={this.onTextChanged}
          placeholder="Search country..."
        />
        {suggestions.length > 0 && (
          <ul>
            {suggestions.map((item) => (
              <li key={item} onClick={() => this.suggestionSelected(item)}>
                {item}
              </li>
            ))}
          </ul>
        )}
        <div className="suggestions-count">Suggestions: {suggestions.length}</div>
      </div>
    );
  }
}

export default AutoCompletedText;

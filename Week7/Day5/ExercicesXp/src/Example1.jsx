import React, { Component } from 'react';
import data from './data.json';

class Example1 extends Component {
  render() {
    return (
      <div className="my-3">
        <h4>Social Medias</h4>
        <ul>
          {data.SocialMedias.map((url, idx) => (
            <li key={idx}>{url}</li>
          ))}
        </ul>
      </div>
    );
  }
}

export default Example1;

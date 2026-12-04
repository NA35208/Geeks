import React, { Component } from 'react';
import data from './data.json';

class Example2 extends Component {
  render() {
    return (
      <div className="my-3">
        <h4>Skills</h4>
        {data.Skills.map((area, idx) => (
          <div key={idx}>
            <strong>{area.Area}</strong>
            <ul>
              {area.SkillSet.map((skill, sIdx) => (
                <li key={sIdx}>{skill.Name}</li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    );
  }
}

export default Example2;

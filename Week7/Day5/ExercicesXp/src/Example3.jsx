import React, { Component } from 'react';
import data from './data.json';

class Example3 extends Component {
  render() {
    return (
      <div className="my-3">
        <h4>Experiences</h4>
        {data.Experiences.map((exp, idx) => (
          <div key={idx} className="mb-3">
            <img src={exp.logo} alt={exp.companyName} width="60" height="60" />
            <div>
              <a href={exp.url} target="_blank" rel="noreferrer">
                {exp.companyName}
              </a>
            </div>
            {exp.roles.map((role, rIdx) => (
              <div key={rIdx}>
                <strong>{role.title}</strong>
                <p>
                  {role.startDate} {role.location}
                </p>
                <p>{role.description}</p>
              </div>
            ))}
          </div>
        ))}
      </div>
    );
  }
}

export default Example3;

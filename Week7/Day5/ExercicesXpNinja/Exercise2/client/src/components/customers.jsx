import React, { Component } from 'react';

class Customers extends Component {
  constructor(props) {
    super(props);
    this.state = {
      customers: []
    };
  }

  componentDidMount() {
    fetch('/api/customers/')
      .then((res) => res.json())
      .then((customers) => this.setState({ customers }))
      .catch((err) => console.error(err));
  }

  render() {
    return (
      <div className="customers-card">
        <h2>Customers</h2>
        <ul>
          {this.state.customers.map((customer) => (
            <li key={customer.id}>
              {customer.firstName} {customer.lastName}
            </li>
          ))}
        </ul>
      </div>
    );
  }
}

export default Customers;

import { useState } from 'react';

export default function App() {
  const [num1, setNum1] = useState('');
  const [num2, setNum2] = useState('');
  const [operation, setOperation] = useState('addition');
  const [result, setResult] = useState(null);

  const handleCalculate = (e) => {
    e.preventDefault();
    const a = parseFloat(num1);
    const b = parseFloat(num2);
    if (Number.isNaN(a) || Number.isNaN(b)) {
      setResult('Please enter two valid numbers.');
      return;
    }

    switch (operation) {
      case 'addition':
        setResult(a + b);
        break;
      case 'subtraction':
        setResult(a - b);
        break;
      case 'multiplication':
        setResult(a * b);
        break;
      case 'division':
        setResult(b === 0 ? 'Cannot divide by zero' : a / b);
        break;
      default:
        setResult(a + b);
    }
  };

  return (
    <div className="calc-container">
      <div className="calc-card">
        <h1>Adding Two Numbers</h1>
        <form onSubmit={handleCalculate} className="calc-form">
          <div className="inputs-row">
            <input
              type="number"
              step="any"
              placeholder="0"
              value={num1}
              onChange={(e) => setNum1(e.target.value)}
            />
            <input
              type="number"
              step="any"
              placeholder="0"
              value={num2}
              onChange={(e) => setNum2(e.target.value)}
            />
          </div>
          <select value={operation} onChange={(e) => setOperation(e.target.value)}>
            <option value="addition">Addition (+)</option>
            <option value="subtraction">Subtraction (-)</option>
            <option value="multiplication">Multiplication (×)</option>
            <option value="division">Division (÷)</option>
          </select>
          <button type="submit">Add Them</button>
        </form>
        {result !== null && <div className="result-display">{result}</div>}
      </div>
    </div>
  );
}

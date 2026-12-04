import { useState } from 'react';
import quotes from './quotes.js';

const colors = [
  '#1b263b',
  '#2b2d42',
  '#3d405b',
  '#264653',
  '#2a9d8f',
  '#6d597a',
  '#b56576',
  '#4a4e69',
  '#1d3557',
  '#5f0f40'
];

function getRandomIndex(max, exclude) {
  let idx = Math.floor(Math.random() * max);
  while (max > 1 && idx === exclude) {
    idx = Math.floor(Math.random() * max);
  }
  return idx;
}

function getRandomColor(exclude) {
  let color = colors[Math.floor(Math.random() * colors.length)];
  while (colors.length > 1 && color === exclude) {
    color = colors[Math.floor(Math.random() * colors.length)];
  }
  return color;
}

export default function App() {
  const [quoteIndex, setQuoteIndex] = useState(() => Math.floor(Math.random() * quotes.length));
  const [bgColor, setBgColor] = useState('#1b263b');
  const [textColor, setTextColor] = useState('#1b263b');
  const [btnColor, setBtnColor] = useState('#1b263b');

  const handleNewQuote = () => {
    const nextIdx = getRandomIndex(quotes.length, quoteIndex);
    const nextColor = getRandomColor(bgColor);
    const nextTextColor = getRandomColor(textColor);
    const nextBtnColor = getRandomColor(btnColor);
    setQuoteIndex(nextIdx);
    setBgColor(nextColor);
    setTextColor(nextTextColor);
    setBtnColor(nextBtnColor);
  };

  const current = quotes[quoteIndex];

  return (
    <div className="page-wrapper" style={{ backgroundColor: bgColor }}>
      <div className="quote-box">
        <h1 className="quote-text" style={{ color: textColor }}>
          "{current.quote}"
        </h1>
        <p className="quote-author" style={{ color: textColor }}>
          - {current.author || 'Unknown'} -
        </p>
        <div className="actions">
          <button
            type="button"
            className="quote-btn"
            style={{ backgroundColor: btnColor }}
            onClick={handleNewQuote}
          >
            New Quote
          </button>
        </div>
      </div>
    </div>
  );
}

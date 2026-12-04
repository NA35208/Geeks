const express = require('express');

const app = express();
app.use(express.json());

app.get('/api/hello', (req, res) => {
  res.send('Hello From Express');
});

app.post('/api/world', (req, res) => {
  console.log(req.body);
  const value = req.body && req.body.post ? req.body.post : '';
  res.send(`I received your POST request. This is what you sent me: ${value}`);
});

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => {
  console.log(`Server listening on port ${PORT}`);
});

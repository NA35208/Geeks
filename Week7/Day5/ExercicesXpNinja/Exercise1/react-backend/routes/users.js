const express = require('express');
const router = express.Router();

router.get('/', function (req, res) {
  res.json([
    { id: 1, username: 'somebody' },
    { id: 2, username: 'somebody_else' }
  ]);
});

module.exports = router;

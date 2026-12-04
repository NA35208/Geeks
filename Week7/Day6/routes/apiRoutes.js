const express = require('express');
const apiController = require('../controllers/apiController');

const router = express.Router();

router.get('/books', apiController.getBooksApi);
router.get('/authors', apiController.getAuthorsApi);
router.get('/stats', apiController.getStatsApi);

module.exports = router;

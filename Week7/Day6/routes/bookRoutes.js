const express = require('express');
const bookController = require('../controllers/bookController');

const router = express.Router();

router.get('/', bookController.listBooks);
router.get('/new', bookController.renderNewBookForm);
router.get('/export/csv', bookController.exportBooksCsv);
router.post('/', bookController.createBook);
router.get('/:id', bookController.showBook);
router.get('/:id/edit', bookController.renderEditBookForm);
router.put('/:id', bookController.updateBook);
router.delete('/:id', bookController.deleteBook);

module.exports = router;

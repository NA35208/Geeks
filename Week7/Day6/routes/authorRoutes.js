const express = require('express');
const authorController = require('../controllers/authorController');

const router = express.Router();

router.get('/', authorController.listAuthors);
router.get('/new', authorController.renderNewAuthorForm);
router.post('/', authorController.createAuthor);
router.get('/:id', authorController.showAuthor);
router.get('/:id/edit', authorController.renderEditAuthorForm);
router.put('/:id', authorController.updateAuthor);
router.delete('/:id', authorController.deleteAuthor);

module.exports = router;

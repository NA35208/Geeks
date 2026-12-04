const mongoose = require('mongoose');

function validateBookInput(body) {
  const errors = [];
  const title = String(body.title || '').trim();
  const isbn = String(body.isbn || '').trim();
  const genre = String(body.genre || '').trim();
  const publishedYear = Number(body.publishedYear);
  const copiesAvailable = Number(body.copiesAvailable);
  const rating = Number(body.rating || 4);
  const rawAuthors = Array.isArray(body.authors)
    ? body.authors
    : body.authors
    ? [body.authors]
    : [];

  if (title.length < 2) errors.push('Book title must be at least 2 characters.');
  if (!/^[0-9Xx-]{10,17}$/.test(isbn)) errors.push('ISBN must be 10-17 digits/hyphens.');
  if (!genre) errors.push('Genre is required.');
  if (Number.isNaN(publishedYear) || publishedYear < 1 || publishedYear > new Date().getFullYear() + 1) {
    errors.push('Published year is out of valid range.');
  }
  if (Number.isNaN(copiesAvailable) || copiesAvailable < 0) {
    errors.push('Copies available must be 0 or greater.');
  }
  if (Number.isNaN(rating) || rating < 1 || rating > 5) {
    errors.push('Rating must be between 1 and 5.');
  }
  const validAuthors = rawAuthors.filter((id) => mongoose.Types.ObjectId.isValid(id));
  if (validAuthors.length === 0) {
    errors.push('Select at least one valid author.');
  }
  return errors;
}

function validateAuthorInput(body) {
  const errors = [];
  const name = String(body.name || '').trim();
  const nationality = String(body.nationality || '').trim();
  if (name.length < 2) errors.push('Author name must be at least 2 characters.');
  if (nationality.length < 2) errors.push('Author nationality is required.');
  if (body.birthYear) {
    const year = Number(body.birthYear);
    if (Number.isNaN(year) || year < 1 || year > new Date().getFullYear()) {
      errors.push('Birth year is invalid.');
    }
  }
  return errors;
}

module.exports = { validateBookInput, validateAuthorInput };

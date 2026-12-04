const Book = require('../models/Book');
const Author = require('../models/Author');
const { getDashboardStats } = require('./dashboardController');

async function getBooksApi(req, res, next) {
  try {
    const books = await Book.find().populate('authors').sort({ createdAt: -1 });
    res.json({ count: books.length, books });
  } catch (err) {
    next(err);
  }
}

async function getAuthorsApi(req, res, next) {
  try {
    const authors = await Author.find().populate('books').sort({ name: 1 });
    res.json({ count: authors.length, authors });
  } catch (err) {
    next(err);
  }
}

async function getStatsApi(req, res, next) {
  try {
    const stats = await getDashboardStats();
    res.json(stats);
  } catch (err) {
    next(err);
  }
}

module.exports = { getBooksApi, getAuthorsApi, getStatsApi };

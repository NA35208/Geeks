const Book = require('../models/Book');
const Author = require('../models/Author');
const { validateBookInput } = require('../middleware/validators');

const ITEMS_PER_PAGE = 6;
const GENRES = ['Fiction', 'Science', 'History', 'Technology', 'Philosophy', 'Biography', 'Fantasy', 'Mystery'];

function normalizeAuthorIds(raw) {
  if (Array.isArray(raw)) return raw;
  return raw ? [raw] : [];
}

function parseTags(raw) {
  if (!raw) return [];
  return String(raw)
    .split(',')
    .map((t) => t.trim())
    .filter(Boolean);
}

async function listBooks(req, res, next) {
  try {
    const page = Math.max(1, parseInt(req.query.page, 10) || 1);
    const search = String(req.query.q || '').trim();
    const genre = String(req.query.genre || '').trim();
    const sort = String(req.query.sort || 'newest');

    const filter = {};
    if (search) {
      filter.$or = [
        { title: { $regex: search, $options: 'i' } },
        { isbn: { $regex: search, $options: 'i' } },
        { tags: { $regex: search, $options: 'i' } }
      ];
    }
    if (genre && GENRES.includes(genre)) {
      filter.genre = genre;
    }

    const sortMap = {
      newest: { createdAt: -1 },
      title: { title: 1 },
      rating: { rating: -1 },
      year: { publishedYear: -1 }
    };

    const totalBooks = await Book.countDocuments(filter);
    const totalPages = Math.max(1, Math.ceil(totalBooks / ITEMS_PER_PAGE));
    const currentPage = Math.min(page, totalPages);

    const books = await Book.find(filter)
      .populate('authors')
      .sort(sortMap[sort] || sortMap.newest)
      .skip((currentPage - 1) * ITEMS_PER_PAGE)
      .limit(ITEMS_PER_PAGE);

    res.render('books/index', {
      title: 'Books Catalog',
      books,
      genres: GENRES,
      currentPage,
      totalPages,
      totalBooks,
      search,
      selectedGenre: genre,
      selectedSort: sort
    });
  } catch (err) {
    next(err);
  }
}

async function renderNewBookForm(req, res, next) {
  try {
    const authors = await Author.find().sort({ name: 1 });
    res.render('books/form', {
      title: 'Add New Book',
      book: { authors: [] },
      authors,
      genres: GENRES,
      isEdit: false,
      errors: []
    });
  } catch (err) {
    next(err);
  }
}

async function createBook(req, res, next) {
  try {
    const errors = validateBookInput(req.body);
    const authorIds = normalizeAuthorIds(req.body.authors);

    if (errors.length > 0) {
      const authors = await Author.find().sort({ name: 1 });
      return res.status(400).render('books/form', {
        title: 'Add New Book',
        book: { ...req.body, authors: authorIds },
        authors,
        genres: GENRES,
        isEdit: false,
        errors
      });
    }

    const book = await Book.create({
      title: req.body.title.trim(),
      isbn: req.body.isbn.trim(),
      genre: req.body.genre,
      publishedYear: Number(req.body.publishedYear),
      copiesAvailable: Number(req.body.copiesAvailable),
      rating: Number(req.body.rating || 4),
      tags: parseTags(req.body.tags),
      description: String(req.body.description || '').trim(),
      authors: authorIds
    });

    await Author.updateMany(
      { _id: { $in: authorIds } },
      { $addToSet: { books: book._id } }
    );

    req.flash('success', `Book "${book.title}" created successfully.`);
    return res.redirect('/books');
  } catch (err) {
    if (err.code === 11000) {
      const authors = await Author.find().sort({ name: 1 });
      return res.status(400).render('books/form', {
        title: 'Add New Book',
        book: req.body,
        authors,
        genres: GENRES,
        isEdit: false,
        errors: ['A book with this ISBN already exists.']
      });
    }
    next(err);
  }
}

async function showBook(req, res, next) {
  try {
    const book = await Book.findById(req.params.id).populate('authors');
    if (!book) {
      req.flash('error', 'Book not found.');
      return res.redirect('/books');
    }
    res.render('books/show', { title: book.title, book });
  } catch (err) {
    next(err);
  }
}

async function renderEditBookForm(req, res, next) {
  try {
    const book = await Book.findById(req.params.id);
    if (!book) {
      req.flash('error', 'Book not found.');
      return res.redirect('/books');
    }
    const authors = await Author.find().sort({ name: 1 });
    res.render('books/form', {
      title: `Edit ${book.title}`,
      book,
      authors,
      genres: GENRES,
      isEdit: true,
      errors: []
    });
  } catch (err) {
    next(err);
  }
}

async function updateBook(req, res, next) {
  try {
    const existing = await Book.findById(req.params.id);
    if (!existing) {
      req.flash('error', 'Book not found.');
      return res.redirect('/books');
    }

    const errors = validateBookInput(req.body);
    const newAuthorIds = normalizeAuthorIds(req.body.authors);

    if (errors.length > 0) {
      const authors = await Author.find().sort({ name: 1 });
      return res.status(400).render('books/form', {
        title: `Edit ${existing.title}`,
        book: { ...req.body, _id: existing._id, authors: newAuthorIds },
        authors,
        genres: GENRES,
        isEdit: true,
        errors
      });
    }

    const oldAuthorIds = existing.authors.map((id) => id.toString());
    existing.title = req.body.title.trim();
    existing.isbn = req.body.isbn.trim();
    existing.genre = req.body.genre;
    existing.publishedYear = Number(req.body.publishedYear);
    existing.copiesAvailable = Number(req.body.copiesAvailable);
    existing.rating = Number(req.body.rating || 4);
    existing.tags = parseTags(req.body.tags);
    existing.description = String(req.body.description || '').trim();
    existing.authors = newAuthorIds;
    await existing.save();

    const removed = oldAuthorIds.filter((id) => !newAuthorIds.includes(id));
    if (removed.length > 0) {
      await Author.updateMany(
        { _id: { $in: removed } },
        { $pull: { books: existing._id } }
      );
    }
    await Author.updateMany(
      { _id: { $in: newAuthorIds } },
      { $addToSet: { books: existing._id } }
    );

    req.flash('success', `Book "${existing.title}" updated successfully.`);
    return res.redirect(`/books/${existing._id}`);
  } catch (err) {
    next(err);
  }
}

async function deleteBook(req, res, next) {
  try {
    const book = await Book.findByIdAndDelete(req.params.id);
    if (!book) {
      req.flash('error', 'Book not found.');
      return res.redirect('/books');
    }
    await Author.updateMany(
      { books: book._id },
      { $pull: { books: book._id } }
    );
    req.flash('success', `Book "${book.title}" deleted.`);
    return res.redirect('/books');
  } catch (err) {
    next(err);
  }
}

async function exportBooksCsv(req, res, next) {
  try {
    const books = await Book.find().populate('authors').sort({ title: 1 });
    const header = 'Title,ISBN,Genre,PublishedYear,CopiesAvailable,Rating,Authors\n';
    const rows = books.map((b) => {
      const authorNames = b.authors.map((a) => a.name).join(' | ');
      const escape = (val) => `"${String(val || '').replace(/"/g, '""')}"`;
      return [
        escape(b.title),
        escape(b.isbn),
        escape(b.genre),
        b.publishedYear,
        b.copiesAvailable,
        b.rating,
        escape(authorNames)
      ].join(',');
    });
    res.setHeader('Content-Type', 'text/csv');
    res.setHeader('Content-Disposition', 'attachment; filename="library-books.csv"');
    res.send(header + rows.join('\n'));
  } catch (err) {
    next(err);
  }
}

module.exports = {
  listBooks,
  renderNewBookForm,
  createBook,
  showBook,
  renderEditBookForm,
  updateBook,
  deleteBook,
  exportBooksCsv
};

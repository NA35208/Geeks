const Author = require('../models/Author');
const Book = require('../models/Book');
const { validateAuthorInput } = require('../middleware/validators');

const ITEMS_PER_PAGE = 6;

async function listAuthors(req, res, next) {
  try {
    const page = Math.max(1, parseInt(req.query.page, 10) || 1);
    const search = String(req.query.q || '').trim();

    const filter = {};
    if (search) {
      filter.$or = [
        { name: { $regex: search, $options: 'i' } },
        { nationality: { $regex: search, $options: 'i' } }
      ];
    }

    const totalAuthors = await Author.countDocuments(filter);
    const totalPages = Math.max(1, Math.ceil(totalAuthors / ITEMS_PER_PAGE));
    const currentPage = Math.min(page, totalPages);

    const authors = await Author.find(filter)
      .populate('books')
      .sort({ name: 1 })
      .skip((currentPage - 1) * ITEMS_PER_PAGE)
      .limit(ITEMS_PER_PAGE);

    res.render('authors/index', {
      title: 'Authors Directory',
      authors,
      currentPage,
      totalPages,
      totalAuthors,
      search
    });
  } catch (err) {
    next(err);
  }
}

function renderNewAuthorForm(req, res) {
  res.render('authors/form', {
    title: 'Add New Author',
    author: {},
    isEdit: false,
    errors: []
  });
}

async function createAuthor(req, res, next) {
  try {
    const errors = validateAuthorInput(req.body);
    if (errors.length > 0) {
      return res.status(400).render('authors/form', {
        title: 'Add New Author',
        author: req.body,
        isEdit: false,
        errors
      });
    }

    const author = await Author.create({
      name: req.body.name.trim(),
      nationality: req.body.nationality.trim(),
      birthYear: req.body.birthYear ? Number(req.body.birthYear) : undefined,
      biography: String(req.body.biography || '').trim()
    });

    req.flash('success', `Author "${author.name}" created successfully.`);
    return res.redirect('/authors');
  } catch (err) {
    next(err);
  }
}

async function showAuthor(req, res, next) {
  try {
    const author = await Author.findById(req.params.id).populate('books');
    if (!author) {
      req.flash('error', 'Author not found.');
      return res.redirect('/authors');
    }
    res.render('authors/show', { title: author.name, author });
  } catch (err) {
    next(err);
  }
}

async function renderEditAuthorForm(req, res, next) {
  try {
    const author = await Author.findById(req.params.id);
    if (!author) {
      req.flash('error', 'Author not found.');
      return res.redirect('/authors');
    }
    res.render('authors/form', {
      title: `Edit ${author.name}`,
      author,
      isEdit: true,
      errors: []
    });
  } catch (err) {
    next(err);
  }
}

async function updateAuthor(req, res, next) {
  try {
    const author = await Author.findById(req.params.id);
    if (!author) {
      req.flash('error', 'Author not found.');
      return res.redirect('/authors');
    }

    const errors = validateAuthorInput(req.body);
    if (errors.length > 0) {
      return res.status(400).render('authors/form', {
        title: `Edit ${author.name}`,
        author: { ...req.body, _id: author._id },
        isEdit: true,
        errors
      });
    }

    author.name = req.body.name.trim();
    author.nationality = req.body.nationality.trim();
    author.birthYear = req.body.birthYear ? Number(req.body.birthYear) : undefined;
    author.biography = String(req.body.biography || '').trim();
    await author.save();

    req.flash('success', `Author "${author.name}" updated successfully.`);
    return res.redirect(`/authors/${author._id}`);
  } catch (err) {
    next(err);
  }
}

async function deleteAuthor(req, res, next) {
  try {
    const author = await Author.findByIdAndDelete(req.params.id);
    if (!author) {
      req.flash('error', 'Author not found.');
      return res.redirect('/authors');
    }

    await Book.updateMany(
      { authors: author._id },
      { $pull: { authors: author._id } }
    );
    await Book.deleteMany({ authors: { $size: 0 } });

    req.flash('success', `Author "${author.name}" and orphaned books removed.`);
    return res.redirect('/authors');
  } catch (err) {
    next(err);
  }
}

module.exports = {
  listAuthors,
  renderNewAuthorForm,
  createAuthor,
  showAuthor,
  renderEditAuthorForm,
  updateAuthor,
  deleteAuthor
};

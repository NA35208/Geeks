const Book = require('../models/Book');
const Author = require('../models/Author');

async function getDashboardStats() {
  const [totalBooks, totalAuthors, genreStats, ratingStats, nationalityStats, copiesAgg] = await Promise.all([
    Book.countDocuments(),
    Author.countDocuments(),
    Book.aggregate([
      { $group: { _id: '$genre', count: { $sum: 1 }, avgRating: { $avg: '$rating' } } },
      { $sort: { count: -1 } }
    ]),
    Book.aggregate([
      { $group: { _id: '$rating', count: { $sum: 1 } } },
      { $sort: { _id: 1 } }
    ]),
    Author.aggregate([
      { $group: { _id: '$nationality', count: { $sum: 1 } } },
      { $sort: { count: -1 } },
      { $limit: 6 }
    ]),
    Book.aggregate([
      { $group: { _id: null, totalCopies: { $sum: '$copiesAvailable' }, avgRating: { $avg: '$rating' } } }
    ])
  ]);

  const topBooks = await Book.find().populate('authors').sort({ rating: -1, copiesAvailable: -1 }).limit(5);

  return {
    totalBooks,
    totalAuthors,
    totalCopies: copiesAgg[0] ? copiesAgg[0].totalCopies : 0,
    averageRating: copiesAgg[0] ? Number(copiesAgg[0].avgRating.toFixed(2)) : 0,
    genreStats,
    ratingStats,
    nationalityStats,
    topBooks
  };
}

async function renderDashboard(req, res, next) {
  try {
    const stats = await getDashboardStats();
    res.render('dashboard', {
      title: 'Library Dashboard',
      stats,
      search: ''
    });
  } catch (err) {
    next(err);
  }
}

module.exports = { renderDashboard, getDashboardStats };

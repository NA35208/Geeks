require('dotenv').config();
const path = require('path');
const express = require('express');
const session = require('express-session');
const methodOverride = require('method-override');
const connectDB = require('./db/connect');
const flashMiddleware = require('./middleware/flash');
const { notFoundHandler, errorHandler } = require('./middleware/errorHandler');
const bookRoutes = require('./routes/bookRoutes');
const authorRoutes = require('./routes/authorRoutes');
const dashboardRoutes = require('./routes/dashboardRoutes');
const apiRoutes = require('./routes/apiRoutes');

const app = express();

app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));

app.use(express.urlencoded({ extended: true }));
app.use(express.json());
app.use(methodOverride('_method'));
app.use(express.static(path.join(__dirname, 'public')));

app.use(
  session({
    secret: process.env.SESSION_SECRET || 'library_dev_secret',
    resave: false,
    saveUninitialized: false
  })
);
app.use(flashMiddleware);

app.use((req, res, next) => {
  res.locals.currentPath = req.path;
  res.locals.search = req.query.q || '';
  next();
});

app.get('/', (req, res) => res.redirect('/books'));
app.use('/books', bookRoutes);
app.use('/authors', authorRoutes);
app.use('/', dashboardRoutes);
app.use('/api', apiRoutes);

app.use(notFoundHandler);
app.use(errorHandler);

const PORT = Number(process.env.PORT || 3000);
if (require.main === module) {
  connectDB()
    .then(() => {
      app.listen(PORT, () => {
        console.log(`Library Management System running on http://localhost:${PORT}`);
      });
    })
    .catch((err) => {
      console.error('Database connection failed:', err.message);
      process.exit(1);
    });
}

module.exports = app;

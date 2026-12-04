function notFoundHandler(req, res) {
  if (req.originalUrl.startsWith('/api')) {
    return res.status(404).json({ error: 'Endpoint not found' });
  }
  return res.status(404).render('error', {
    title: 'Page Not Found',
    status: 404,
    message: 'The requested resource could not be found.'
  });
}

function errorHandler(err, req, res, next) {
  const status = err.statusCode || 500;
  const message = err.message || 'Internal Server Error';
  if (req.originalUrl.startsWith('/api')) {
    return res.status(status).json({ error: message });
  }
  return res.status(status).render('error', {
    title: 'Server Error',
    status,
    message
  });
}

module.exports = { notFoundHandler, errorHandler };

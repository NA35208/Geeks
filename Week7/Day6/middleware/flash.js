function flashMiddleware(req, res, next) {
  if (!req.session) {
    res.locals.flash = { success: [], error: [] };
    req.flash = () => {};
    return next();
  }
  if (!req.session.flash) {
    req.session.flash = { success: [], error: [] };
  }
  res.locals.flash = {
    success: [...req.session.flash.success],
    error: [...req.session.flash.error]
  };
  req.session.flash = { success: [], error: [] };

  req.flash = (type, message) => {
    if (!req.session.flash[type]) {
      req.session.flash[type] = [];
    }
    req.session.flash[type].push(message);
  };

  return next();
}

module.exports = flashMiddleware;

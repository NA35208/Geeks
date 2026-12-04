const express = require('express');
const { renderDashboard } = require('../controllers/dashboardController');

const router = express.Router();

router.get('/dashboard', renderDashboard);

module.exports = router;

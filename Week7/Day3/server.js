const express = require('express');

const app = express();
app.use(express.json());

const INTERNAL_SERVICE_TOKEN = process.env.INTERNAL_SERVICE_TOKEN || 'dev-internal-token';

const orders = {
  A104: {
    order_id: 'A104',
    owner_id: 'demo-user-1',
    status: 'shipped',
    carrier: 'ExpressPost',
    delivery_estimate: '2026-12-10',
    tracking_number: 'TRK98124'
  },
  A205: {
    order_id: 'A205',
    owner_id: 'demo-user-1',
    status: 'processing',
    carrier: null,
    delivery_estimate: null,
    tracking_number: null
  },
  A407: {
    order_id: 'A407',
    owner_id: 'demo-user-2',
    status: 'delivered',
    carrier: 'ExpressPost',
    delivery_estimate: '2026-12-01',
    tracking_number: 'TRK77412'
  }
};

function requireInternalService(req, res, next) {
  const token = req.get('X-Service-Token');
  if (!token || token !== INTERNAL_SERVICE_TOKEN) {
    return res.status(401).json({ error: 'unauthorized_internal_access' });
  }
  return next();
}

app.get('/internal/orders/:orderId', requireInternalService, (req, res) => {
  const userId = req.get('X-User-Id');
  const orderId = String(req.params.orderId || '').toUpperCase();
  const order = orders[orderId];

  if (!userId || !order || order.owner_id !== userId) {
    return res.status(404).json({ error: 'unavailable', order_id: orderId });
  }

  return res.status(200).json({
    order_id: order.order_id,
    status: order.status,
    carrier: order.carrier,
    delivery_estimate: order.delivery_estimate,
    tracking_number: order.tracking_number
  });
});

app.get('/health', (req, res) => {
  res.status(200).json({ status: 'ok' });
});

const PORT = Number(process.env.ORDER_SERVICE_PORT || 3001);
if (require.main === module) {
  app.listen(PORT, '127.0.0.1', () => {
    console.log(`Internal order service listening on http://127.0.0.1:${PORT}`);
  });
}

module.exports = { app, orders, INTERNAL_SERVICE_TOKEN };

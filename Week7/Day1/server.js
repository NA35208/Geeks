const express = require('express');

const app = express();
app.use(express.json());

const orders = {
  A104: {
    order_id: "A104",
    status: "shipped",
    carrier: "ExpressPost",
    delivery_estimate: "2026-12-10",
    tracking_number: "TRK98124"
  },
  A205: {
    order_id: "A205",
    status: "processing",
    carrier: null,
    delivery_estimate: null,
    tracking_number: null
  },
  A407: {
    order_id: "A407",
    status: "delivered",
    carrier: "ExpressPost",
    delivery_estimate: "2026-12-01",
    tracking_number: "TRK77412"
  }
};

app.get('/orders/:orderId', (req, res) => {
  const orderId = String(req.params.orderId || '').toUpperCase();
  const order = orders[orderId];
  if (!order) {
    return res.status(404).json({ error: "Order not found", order_id: orderId });
  }
  return res.status(200).json(order);
});

app.patch('/orders/:orderId', (req, res) => {
  const orderId = String(req.params.orderId || '').toUpperCase();
  if (!orders[orderId]) {
    return res.status(404).json({ error: "Order not found", order_id: orderId });
  }
  orders[orderId] = { ...orders[orderId], ...req.body };
  return res.status(200).json({ order: orders[orderId] });
});

app.get('/health', (req, res) => {
  res.status(200).json({ status: "ok" });
});

const PORT = Number(process.env.ORDER_SERVICE_PORT || 3001);
if (require.main === module) {
  app.listen(PORT, '127.0.0.1', () => {
    console.log(`Express order service listening on http://127.0.0.1:${PORT}`);
  });
}

module.exports = { app, orders };

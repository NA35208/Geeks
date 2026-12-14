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

// Keyed by `${ownerId}::${actionKey}` to enforce idempotency and detect payload conflicts.
const ticketsByActionKey = new Map();
const ticketsList = [];
let ticketCounter = 1001;

function requireInternalService(req, res, next) {
  const token = req.get('X-Service-Token');
  if (!token || token !== INTERNAL_SERVICE_TOKEN) {
    return res.status(401).json({ error: 'unauthorized_internal_access' });
  }
  return next();
}

app.get('/internal/orders/:orderId', requireInternalService, (req, res) => {
  const userId = req.get('X-User-Id');
  const orderId = String(req.params.orderId || '').trim().toUpperCase();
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

app.post('/internal/tickets', requireInternalService, (req, res) => {
  const userId = req.get('X-User-Id');
  const actionKey = String(req.get('Idempotency-Key') || (req.body && req.body.action_id) || '').trim();
  const orderId = String((req.body && req.body.order_id) || '').trim().toUpperCase();
  const summary = String((req.body && req.body.summary) || '').trim();

  if (!userId) {
    return res.status(400).json({ error: 'missing_user_id' });
  }
  if (!actionKey) {
    return res.status(400).json({ error: 'missing_idempotency_key' });
  }
  if (!orderId || !summary) {
    return res.status(400).json({ error: 'invalid_ticket_payload' });
  }

  const order = orders[orderId];
  if (!order || order.owner_id !== userId) {
    return res.status(404).json({ error: 'unavailable', order_id: orderId });
  }

  const scopedKey = `${userId}::${actionKey}`;
  const existing = ticketsByActionKey.get(scopedKey);
  if (existing) {
    if (existing.order_id !== orderId || existing.summary !== summary) {
      return res.status(409).json({
        error: 'idempotency_conflict',
        message: 'Action key cannot be reused with a different payload.',
        action_id: actionKey
      });
    }
    return res.status(200).json({
      ticket_id: existing.ticket_id,
      order_id: existing.order_id,
      summary: existing.summary,
      owner_id: existing.owner_id,
      action_id: existing.action_id,
      status: 'created',
      idempotent_replay: true
    });
  }

  const ticket = {
    ticket_id: `TCK-${ticketCounter++}`,
    order_id: orderId,
    summary,
    owner_id: userId,
    action_id: actionKey,
    created_at: new Date().toISOString()
  };

  ticketsByActionKey.set(scopedKey, ticket);
  ticketsList.push(ticket);

  return res.status(201).json({
    ticket_id: ticket.ticket_id,
    order_id: ticket.order_id,
    summary: ticket.summary,
    owner_id: ticket.owner_id,
    action_id: ticket.action_id,
    status: 'created',
    idempotent_replay: false
  });
});

app.get('/internal/tickets', requireInternalService, (req, res) => {
  const userId = req.get('X-User-Id');
  if (!userId) {
    return res.status(400).json({ error: 'missing_user_id' });
  }
  const userTickets = ticketsList.filter((t) => t.owner_id === userId);
  return res.status(200).json({ tickets: userTickets });
});

app.get('/health', (req, res) => {
  res.status(200).json({ status: 'ok', ticket_count: ticketsList.length });
});

const PORT = Number(process.env.ORDER_SERVICE_PORT || 3001);
if (require.main === module) {
  app.listen(PORT, '127.0.0.1', () => {
    console.log(`Internal order & ticket service listening on http://127.0.0.1:${PORT}`);
  });
}

module.exports = { app, orders, ticketsByActionKey, ticketsList, INTERNAL_SERVICE_TOKEN };

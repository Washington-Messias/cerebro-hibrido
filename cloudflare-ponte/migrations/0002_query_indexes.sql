-- Additive indexes only. Safe to apply after 0001_schema.sql.
CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders(created_at, id);
CREATE INDEX IF NOT EXISTS idx_debates_order_created ON debates(order_id, created_at, id);
CREATE INDEX IF NOT EXISTS idx_stances_order_author_created ON stances(order_id, author, created_at, id);
CREATE INDEX IF NOT EXISTS idx_decisions_order_created ON decisions(order_id, created_at, id);
CREATE INDEX IF NOT EXISTS idx_alerts_status_created ON alerts(status, created_at);

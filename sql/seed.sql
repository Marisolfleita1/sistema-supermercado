USE supermercado_db;

INSERT INTO roles (nombre, venta, abm, kpis) VALUES
  ('Cajero',     TRUE,  FALSE, FALSE),
  ('Supervisor', TRUE,  TRUE,  FALSE),
  ('Gerente',    TRUE,  TRUE,  TRUE);
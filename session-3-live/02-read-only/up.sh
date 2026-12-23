#!/usr/bin/env bash
# up.sh -- start a throwaway postgres 17 container with a tiny shop dataset and a select-only role.
# Run it from this folder: bash up.sh   (safe to run again; it rebuilds the same data)
set -euo pipefail
NAME=s3live
IMG=postgres:17

command -v docker >/dev/null 2>&1 || {
  echo "missing tool: docker. Install Docker Desktop, then run this again."
  exit 2
}
docker info >/dev/null 2>&1 || {
  echo "docker is not running. Start Docker Desktop, then run this again."
  exit 2
}

if [ -z "$(docker ps -aq -f "name=^/${NAME}$")" ]; then
  echo "creating container ${NAME} (${IMG}, no published port)"
  docker run -d --name "$NAME" -e POSTGRES_HOST_AUTH_METHOD=trust "$IMG" >/dev/null
else
  echo "reusing existing container ${NAME}"
  docker start "$NAME" >/dev/null
fi

i=0
until docker exec "$NAME" pg_isready -U postgres >/dev/null 2>&1; do
  i=$((i + 1))
  if [ "$i" -ge 60 ]; then echo "postgres: not ready after 60s"; exit 2; fi
  sleep 1
done
echo "postgres: ready"

docker exec -i "$NAME" psql -q -U postgres -v ON_ERROR_STOP=1 <<'SQL'
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;
CREATE TABLE customers (id int PRIMARY KEY, name text, city text);
INSERT INTO customers VALUES
  (1, 'Nova Cafe', 'Cairo'),
  (2, 'Blue Bakery', 'Alexandria'),
  (3, 'Green Grocer', 'Giza'),
  (4, 'FastFix Tools', 'Cairo'),
  (5, 'Soft Chairs Co', 'Luxor'),
  (6, 'Daily Dairy', 'Port Said');
CREATE TABLE orders (
  id          int PRIMARY KEY,
  customer_id int REFERENCES customers (id),
  ordered_at  date,
  gross       numeric(10, 2),
  discount    numeric(10, 2),
  refund      numeric(10, 2),
  status      text CHECK (status IN ('paid', 'refunded', 'test'))
);
INSERT INTO orders VALUES
  (1,  1, '2026-01-05', 120.00, 10.00,   0.00, 'paid'),
  (2,  2, '2026-01-09',  80.50,  0.00,   0.00, 'paid'),
  (3,  3, '2026-01-14',  45.25,  5.25,   0.00, 'paid'),
  (4,  4, '2026-01-20', 300.00, 30.00, 300.00, 'refunded'),
  (5,  5, '2026-02-02',  60.00,  0.00,   0.00, 'paid'),
  (6,  6, '2026-02-11', 150.75, 15.00,   0.00, 'paid'),
  (7,  1, '2026-02-18',  99.99,  0.00,  99.99, 'refunded'),
  (8,  2, '2026-02-25', 210.00, 20.00,   0.00, 'paid'),
  (9,  3, '2026-03-03',  35.40,  3.40,   0.00, 'test'),
  (10, 4, '2026-03-12', 500.00, 50.00,   0.00, 'paid'),
  (11, 5, '2026-03-19',  75.00,  5.00,   0.00, 'paid'),
  (12, 6, '2026-03-27', 120.00, 12.00, 120.00, 'refunded'),
  (13, 1, '2026-04-06',  88.00,  8.00,   0.00, 'paid'),
  (14, 2, '2026-04-15', 260.30,  0.00,   0.00, 'paid'),
  (15, 3, '2026-04-22',  19.99,  2.00,   0.00, 'test'),
  (16, 4, '2026-05-01', 340.00, 34.00,   0.00, 'paid'),
  (17, 5, '2026-05-10',  55.55,  5.55,   0.00, 'paid'),
  (18, 6, '2026-05-21', 180.00, 18.00, 180.00, 'refunded'),
  (19, 1, '2026-06-02',  95.00,  0.00,   0.00, 'paid'),
  (20, 2, '2026-06-15', 430.00, 43.00,   0.00, 'paid'),
  (21, 3, '2026-06-24',  27.80,  2.80,   0.00, 'test'),
  (22, 4, '2026-07-03', 155.60, 15.60,   0.00, 'paid'),
  (23, 5, '2026-08-12',  66.00,  6.00,  66.00, 'refunded'),
  (24, 6, '2026-09-01', 240.00, 24.00,   0.00, 'test');
DO $do$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'agent_ro') THEN
    CREATE ROLE agent_ro LOGIN;
  END IF;
END $do$;
GRANT SELECT ON customers, orders TO agent_ro;
ALTER ROLE agent_ro SET statement_timeout = '5s';
SQL

CUST=$(docker exec "$NAME" psql -U postgres -t -A -c "SELECT count(*) FROM customers")
ORDS=$(docker exec "$NAME" psql -U postgres -t -A -c "SELECT count(*) FROM orders")
RO=$(docker exec "$NAME" psql -U agent_ro -d postgres -t -A -c "SELECT count(*) FROM orders")
echo "data: ${CUST} customers, ${ORDS} orders (agent_ro sees ${RO})"
echo "role agent_ro: select-only, statement timeout 5s"
echo "OK: up"

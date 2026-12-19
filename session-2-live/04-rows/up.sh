#!/usr/bin/env bash
# up.sh -- start the s2live postgres container with the notes table and row level security.
# Run it from this folder: bash up.sh   (safe to run twice; it rebuilds the same state)
set -eu

if ! command -v docker >/dev/null 2>&1; then
  echo "docker: not found. install Docker Desktop, then run this again."
  exit 2
fi

# rebuild from scratch, so run two lands on the same state as run one
docker rm -f s2live >/dev/null 2>&1 || true
docker run -d --name s2live -e POSTGRES_PASSWORD=s2live pgvector/pgvector:pg17 >/dev/null

for i in $(seq 1 60); do
  if docker exec s2live pg_isready -U postgres >/dev/null 2>&1; then break; fi
  if [ "$i" = 60 ]; then echo "postgres: not ready in time"; exit 2; fi
  sleep 1
done
echo "container s2live up (pgvector/pgvector:pg17, no published port)"

docker exec -i s2live psql -U postgres -v ON_ERROR_STOP=1 -q <<'SQL'
CREATE ROLE client_a LOGIN;
CREATE ROLE client_b LOGIN;
CREATE TABLE notes (id serial PRIMARY KEY, client text NOT NULL, body text NOT NULL);
INSERT INTO notes (client, body) VALUES
  ('client_a', 'invoice paid'),
  ('client_a', 'wants a refund'),
  ('client_b', 'new order'),
  ('client_b', 'address change');
ALTER TABLE notes ENABLE ROW LEVEL SECURITY;
CREATE POLICY notes_client ON notes USING (client = current_user);
GRANT SELECT ON notes TO client_a, client_b;
SQL

echo "notes rows (measured):"
docker exec s2live psql -U postgres -Atc \
  "SELECT '  ' || client || ': ' || count(*) || ' rows' FROM notes GROUP BY client ORDER BY client;"
echo "policy: each role sees rows where client = current_user"
echo "READY"

#!/bin/sh
set -e

# Small wait-for-db then exec provided command; if no args, keep container running.
echo "Entrypoint: waiting for database..."
python - <<PY
import os, time
import sys
try:
    import mysql.connector
except Exception:
    print('mysql-connector not installed in container')
    sys.exit(1)

host = os.environ.get('DB_HOST', 'db')
user = os.environ.get('DB_USER', 'root')
password = os.environ.get('DB_PASSWORD', os.environ.get('MYSQL_ROOT_PASSWORD', ''))
db = os.environ.get('DB_NAME', os.environ.get('MYSQL_DATABASE', 'sillas'))

for i in range(60):
    try:
        conn = mysql.connector.connect(host=host, user=user, password=password)
        conn.close()
        print('Database reachable')
        break
    except Exception as e:
        print('Waiting for DB (%s): %s' % (host, e))
        time.sleep(1)
else:
    print('Timed out waiting for DB', file=sys.stderr)
    sys.exit(1)
PY

if [ "$#" -gt 0 ]; then
  echo "Running: $@"
  exec "$@"
else
  echo "No command given; keeping container running. Use 'docker-compose run populator python scripts/populate_small.py ...' to run scripts." 
  # keep container alive for debugging
  tail -f /dev/null
fi

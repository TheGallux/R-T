#!/bin/sh

set -e

export PGHOST=/var/run/postgresql
export DB_USER=postgres
export DB_NAME=brawl_stars

# Launch the environment
if [ ! -d venv ]; then
    echo " === Initializing the environment ==="

    python3 -m venv venv
    . venv/bin/activate
    pip install -r requirements.txt
else
    echo " === Environment already initialized ==="
    . venv/bin/activate
fi

echo

# Create linker file if it doesn't exist
if [ ! -f link.json ]; then
    echo " === Creating linker file ==="
    echo "{}" > link.json
else
    echo " === Linker file already exists ==="
fi

echo

# Check PostgreSQL
if ! pg_isready -q; then
    echo "ERROR: PostgreSQL is not running!"
    exit 1
fi

# Check whether database exists
DB_EXISTS=$(sudo -u postgres psql -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname = '$DB_NAME'")

if [ "$DB_EXISTS" != "1" ]; then
    echo " === Creating database ==="

    sudo -u postgres createdb "$DB_NAME"
    sudo -u postgres psql -d "$DB_NAME" -f create_database.sql
else
    echo " === Database already exists ==="
fi

# Launch the code
echo " === Launching the code ==="

while true; do
    echo " === Launching bot for 24 hours ==="

    timeout 86400 python main.py || true

    echo " === Restarting bot in 5 seconds... ==="
    sleep 5
done

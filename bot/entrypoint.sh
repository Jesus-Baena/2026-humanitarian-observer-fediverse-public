#!/bin/sh
set -e

echo "Humanitarian Observer bot starting..."

# Keep source registry in sync on every container start.
if python seed_sources.py; then
    echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] Sources seeded successfully."
else
    echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] WARNING: source seeding failed; continuing with existing rows."
fi

while true; do
    echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] Running pipeline..."
    if ! python main.py; then
        echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] WARNING: pipeline run failed; retrying next cycle."
    fi
    echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] Sleeping 900s until next cycle..."
    sleep 900
done

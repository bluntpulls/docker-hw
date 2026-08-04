#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p data

USE_SQLITE=1 python manage.py dumpdata \
  --natural-foreign \
  --natural-primary \
  --exclude contenttypes \
  --exclude auth.Permission \
  --exclude sessions \
  --exclude admin.logentry \
  --exclude silk \
  -o data/sqlite_dump.json

echo "Wrote $ROOT/data/sqlite_dump.json"
echo "Start stack with LOAD_FIXTURE=1 in .env, then set LOAD_FIXTURE=0."

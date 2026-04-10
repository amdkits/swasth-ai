#!/bin/bash
set -e

cd "$(dirname "$0")"

echo "Installing dependencies..."
pip install -r backend/requirements.txt --break-system-packages -q

echo "Running data ingestion (first time setup)..."
python scripts/ingest_data.py

echo "Starting backend server..."
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

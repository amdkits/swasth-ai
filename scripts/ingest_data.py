#!/usr/bin/env python3
"""
Data ingestion script.
Loads all YAML files from /data and ingests into ChromaDB.
Run this ONCE before starting the server.
"""

import sys
from pathlib import Path

repo_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(repo_root))

from backend.app.core.settings import settings
from backend.app.repositories.vector_db import VectorDatabase
import yaml

def load_yaml_files(data_dir: Path):
    documents = []
    for yml_file in data_dir.glob("*.yml"):
        with open(yml_file, "r", encoding="utf-8") as f:
            try:
                data = yaml.safe_load(f)
                if not data:
                    continue
                topic = yml_file.stem
                for pair in data:
                    if not isinstance(pair, list):
                        continue
                    for item in pair:
                        if isinstance(item, str) and len(item.strip()) > 5:
                            documents.append({
                                "content": item.strip(),
                                "metadata": {"source": topic, "file": yml_file.name}
                            })
            except Exception as e:
                print(f"Warning: could not parse {yml_file.name}: {e}")
    return documents

def main():
    print("Starting data ingestion...")

    vector_db = VectorDatabase(
        persist_directory=settings.chroma_persist_directory,
        collection_name=settings.chroma_collection_name,
    )

    data_dir = repo_root / "data"
    if not data_dir.exists():
        print(f"Data directory not found: {data_dir}")
        return

    print("Clearing existing collection...")
    vector_db.clear_collection()

    print("Loading YAML files...")
    documents = load_yaml_files(data_dir)
    print(f"Found {len(documents)} text entries across all YAML files")

    print("Ingesting into ChromaDB...")
    vector_db.add_documents(documents)

    print(f"\nDone! {len(documents)} documents ingested.")

if __name__ == "__main__":
    main()

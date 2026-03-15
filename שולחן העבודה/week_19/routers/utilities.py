import json
from pathlib import Path
from fastapi import APIRouter, HTTPException
from elasticsearch import helpers
from core.config import es, INDEX_NAME, INDEX_MAPPING

router = APIRouter(tags=["Utilities"])


@router.get("/health")
def health_check():
    try:
        info = es.info()
        return {"status": "connected", "es_version": info["version"]["number"], "cluster": info["cluster_name"]}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"ES unavailable: {str(e)}")


@router.post("/load-sample-data")
def load_sample_data():
    if not es.indices.exists(index=INDEX_NAME):
        es.indices.create(index=INDEX_NAME, body=INDEX_MAPPING)

    json_path = Path("data/border_alerts.json")
    if not json_path.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {json_path}")

    with open(json_path, "r") as f:
        sample_events = json.load(f)

    if not sample_events:
        raise HTTPException(status_code=400, detail="JSON file is empty")

    actions = [{"_index": INDEX_NAME, "_source": event} for event in sample_events]
    success, errors = helpers.bulk(es, actions)
    es.indices.refresh(index=INDEX_NAME)

    return {"indexed": success, "errors": len(errors) if errors else 0}

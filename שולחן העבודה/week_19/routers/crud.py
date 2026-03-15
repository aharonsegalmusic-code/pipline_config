from fastapi import APIRouter, HTTPException
from elasticsearch import helpers
from core.config import es, INDEX_NAME
from core.models import Event

router = APIRouter(prefix="/events", tags=["CRUD"])


@router.post("")
def create_event(event: Event):
    result = es.index(index=INDEX_NAME, document=event.model_dump())
    return {"message": "Event indexed", "id": result["_id"], "result": result["result"]}


@router.post("/bulk")
def bulk_insert(events: list[Event]):
    if not events:
        raise HTTPException(status_code=400, detail="Empty list")
    actions = [{"_index": INDEX_NAME, "_source": e.model_dump()} for e in events]
    success, errors = helpers.bulk(es, actions)
    return {"indexed": success, "errors": len(errors) if errors else 0}


@router.get("/{doc_id}")
def get_event(doc_id: str):
    try:
        result = es.get(index=INDEX_NAME, id=doc_id)
        return result["_source"]
    except Exception:
        raise HTTPException(status_code=404, detail="Document not found")


@router.delete("/{doc_id}")
def delete_event(doc_id: str):
    try:
        es.delete(index=INDEX_NAME, id=doc_id)
        return {"message": "Deleted"}
    except Exception:
        raise HTTPException(status_code=404, detail="Document not found")

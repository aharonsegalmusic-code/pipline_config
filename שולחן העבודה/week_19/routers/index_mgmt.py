from fastapi import APIRouter, HTTPException
from core.config import es, INDEX_NAME, INDEX_MAPPING

router = APIRouter(prefix="/index", tags=["Index Management"])


@router.post("/create")
def create_index():
    if es.indices.exists(index=INDEX_NAME):
        return {"message": f"Index '{INDEX_NAME}' already exists"}
    es.indices.create(index=INDEX_NAME, body=INDEX_MAPPING)
    return {"message": f"Index '{INDEX_NAME}' created with explicit mappings"}


@router.delete("/delete")
def delete_index():
    if not es.indices.exists(index=INDEX_NAME):
        raise HTTPException(status_code=404, detail="Index does not exist")
    es.indices.delete(index=INDEX_NAME)
    return {"message": f"Index '{INDEX_NAME}' deleted"}


@router.get("/info")
def index_info():
    if not es.indices.exists(index=INDEX_NAME):
        raise HTTPException(status_code=404, detail="Index does not exist")
    mapping = es.indices.get_mapping(index=INDEX_NAME)
    count = es.count(index=INDEX_NAME)["count"]
    return {"document_count": count, "mapping": mapping}

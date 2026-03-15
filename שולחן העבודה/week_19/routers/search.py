from fastapi import APIRouter, Query
from typing import Optional
from core.config import es, INDEX_NAME
from core.models import format_hits

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/all")
def search_all(size: int = Query(default=20, le=100)):
    query = {"query": {"match_all": {}}, "size": size}
    return format_hits(es.search(index=INDEX_NAME, body=query))


@router.get("/by-zone")
def search_by_zone(zone: str = Query(..., example="zone-10")):
    query = {"query": {"term": {"zone": zone}}}
    return format_hits(es.search(index=INDEX_NAME, body=query))


@router.get("/by-border")
def search_by_border(border: str = Query(..., example="jordan")):
    query = {"query": {"term": {"border": border}}}
    return format_hits(es.search(index=INDEX_NAME, body=query))


@router.get("/by-priority")
def search_by_priority(priority: str = Query(..., example="URGENT")):
    query = {"query": {"term": {"priority": priority}}}
    return format_hits(es.search(index=INDEX_NAME, body=query))


@router.get("/distance-range")
def search_by_distance(
    min_distance: float = Query(0, example=0),
    max_distance: float = Query(500, example=500),
):
    query = {"query": {"range": {"distance_from_fence_m": {"gte": min_distance, "lte": max_distance}}}}
    return format_hits(es.search(index=INDEX_NAME, body=query))


@router.get("/time-range")
def search_by_time(
    start: str = Query(..., example="2026-02-15T00:00:00"),
    end: str = Query(..., example="2026-02-17T00:00:00"),
):
    query = {"query": {"range": {"timestamp": {"gte": start, "lte": end}}}}
    return format_hits(es.search(index=INDEX_NAME, body=query))


@router.get("/people-detected")
def search_by_people(min_people: int = Query(1, ge=0)):
    query = {"query": {"range": {"people_count": {"gte": min_people}}}}
    return format_hits(es.search(index=INDEX_NAME, body=query))


@router.get("/combined", tags=["Search - Advanced"])
def combined_search(
    border: Optional[str] = None,
    zone: Optional[str] = None,
    priority: Optional[str] = None,
    min_people: Optional[int] = None,
    max_distance: Optional[float] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    min_visibility: Optional[float] = None,
):
    """Bool query - combine any filters dynamically."""
    filters = []

    if border:
        filters.append({"term": {"border": border}})
    if zone:
        filters.append({"term": {"zone": zone}})
    if priority:
        filters.append({"term": {"priority": priority}})
    if min_people is not None:
        filters.append({"range": {"people_count": {"gte": min_people}}})
    if max_distance is not None:
        filters.append({"range": {"distance_from_fence_m": {"lte": max_distance}}})
    if min_visibility is not None:
        filters.append({"range": {"visibility_quality": {"gte": min_visibility}}})
    if start_time or end_time:
        time_range = {}
        if start_time:
            time_range["gte"] = start_time
        if end_time:
            time_range["lte"] = end_time
        filters.append({"range": {"timestamp": time_range}})

    if not filters:
        query = {"query": {"match_all": {}}}
    else:
        query = {"query": {"bool": {"filter": filters}}}

    query["sort"] = [{"timestamp": {"order": "desc"}}]
    query["size"] = 50

    return format_hits(es.search(index=INDEX_NAME, body=query))

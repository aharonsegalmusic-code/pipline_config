from fastapi import APIRouter, Query
from core.config import es, INDEX_NAME

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/events-per-zone")
def events_per_zone():
    query = {"size": 0, "aggs": {"zones": {"terms": {"field": "zone", "size": 50}}}}
    buckets = es.search(index=INDEX_NAME, body=query)["aggregations"]["zones"]["buckets"]
    return {b["key"]: b["doc_count"] for b in buckets}


@router.get("/events-per-border")
def events_per_border():
    query = {"size": 0, "aggs": {"borders": {"terms": {"field": "border", "size": 50}}}}
    buckets = es.search(index=INDEX_NAME, body=query)["aggregations"]["borders"]["buckets"]
    return {b["key"]: b["doc_count"] for b in buckets}


@router.get("/avg-people-per-zone")
def avg_people_per_zone():
    query = {
        "size": 0,
        "aggs": {
            "zones": {
                "terms": {"field": "zone", "size": 50},
                "aggs": {"avg_people": {"avg": {"field": "people_count"}}},
            }
        },
    }
    buckets = es.search(index=INDEX_NAME, body=query)["aggregations"]["zones"]["buckets"]
    return {
        b["key"]: {"count": b["doc_count"], "avg_people": round(b["avg_people"]["value"] or 0, 2)}
        for b in buckets
    }


@router.get("/distance-stats")
def distance_stats():
    query = {"size": 0, "aggs": {"distance_stats": {"stats": {"field": "distance_from_fence_m"}}}}
    return es.search(index=INDEX_NAME, body=query)["aggregations"]["distance_stats"]


@router.get("/priority-breakdown")
def priority_breakdown():
    query = {
        "size": 0,
        "aggs": {"priorities": {"terms": {"field": "priority", "size": 20, "missing": "NONE"}}},
    }
    buckets = es.search(index=INDEX_NAME, body=query)["aggregations"]["priorities"]["buckets"]
    return {b["key"]: b["doc_count"] for b in buckets}


@router.get("/timeline")
def event_timeline(interval: str = Query("1h", example="1h")):
    query = {
        "size": 0,
        "aggs": {"timeline": {"date_histogram": {"field": "timestamp", "fixed_interval": interval}}},
    }
    buckets = es.search(index=INDEX_NAME, body=query)["aggregations"]["timeline"]["buckets"]
    return [{"time": b["key_as_string"], "count": b["doc_count"]} for b in buckets if b["doc_count"] > 0]

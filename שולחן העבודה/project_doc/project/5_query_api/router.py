"""
api routes for the 5_query_api service
gets: http requests
gives: podcast metadata from elasticsearch, audio bytes from mongodb
"""

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import Response
import dal

router = APIRouter()


@router.get("/files")
def get_all_files(request: Request):
    elasticsearch_client = request.app.state.elasticsearch_client
    config               = request.app.state.config
    return dal.get_all_files(elasticsearch_client, config.ES_INDEX)


@router.get("/files/bds")
def get_bds_files(request: Request):
    elasticsearch_client = request.app.state.elasticsearch_client
    config               = request.app.state.config
    return dal.get_bds_files(elasticsearch_client, config.ES_INDEX)


@router.get("/files/threat/{threat_level}")
def get_files_by_threat(request: Request, threat_level: str):
    if threat_level not in ("none", "medium", "high"):
        raise HTTPException(status_code=400, detail="threat_level must be none, medium, or high")
    elasticsearch_client = request.app.state.elasticsearch_client
    config               = request.app.state.config
    return dal.get_files_by_threat_level(elasticsearch_client, config.ES_INDEX, threat_level)


@router.get("/files/{file_id}")
def get_file(request: Request, file_id: str):
    elasticsearch_client = request.app.state.elasticsearch_client
    config               = request.app.state.config
    try:
        return dal.get_file_by_id(elasticsearch_client, config.ES_INDEX, file_id)
    except Exception:
        raise HTTPException(status_code=404, detail="file not found")


@router.get("/audio/{file_id}")
def get_audio(request: Request, file_id: str):
    mongo_collection = request.app.state.mongo_collection
    audio_bytes = dal.get_audio_from_mongo(mongo_collection, file_id)
    if audio_bytes is None:
        raise HTTPException(status_code=404, detail="audio not found")
    return Response(content=audio_bytes, media_type="audio/wav")

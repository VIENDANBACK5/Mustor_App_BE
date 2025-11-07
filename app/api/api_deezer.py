"""
Deezer API Endpoints - No Authentication Required
"""
import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.orm import Session

from app.services.srv_deezer import deezer_service
from app.api.api_auth import get_current_user
from app.models.model_user import User
from app.core.database import get_db
from app.crud.crud_listening_history import listening_history_crud
from app.schemas.sche_listening_history import ListeningHistoryCreate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/deezer", tags=["Deezer Music"])


@router.get("/search/tracks")
async def search_tracks(
    q: str = Query(..., description="Search query"),
    limit: int = Query(10, ge=1, le=50, description="Number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination")
):
    """
    Search for tracks on Deezer
    
    - **q**: Search query string
    - **limit**: Maximum number of results (1-50, default: 10)
    - **offset**: Index of first result (default: 0)
    """
    try:
        results = await deezer_service.search_tracks(q, limit, offset)
        return {
            "code": 200,
            "message": "Success",
            "data": results
        }
    except Exception as e:
        logger.error(f"Error searching tracks: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tracks/{track_id}")
async def get_track(track_id: str):
    """
    Get detailed information about a specific track
    
    - **track_id**: The Deezer ID of the track
    """
    try:
        track = await deezer_service.get_track(track_id)
        return {
            "code": 200,
            "message": "Success",
            "data": track
        }
    except Exception as e:
        logger.error(f"Error getting track: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tracks/{track_id}/play")
async def play_track(
    track_id: str,
    play_duration_seconds: int = Query(0, ge=0, description="Duration played in seconds"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Play a track and automatically save to listening history
    
    - **track_id**: The Deezer ID of the track
    - **play_duration_seconds**: Duration played (optional, default: 0)
    
    Returns track details and saves to user's listening history
    """
    try:
        # Get track details from Deezer
        track_detail = await deezer_service.get_track(track_id)
        
        # Prepare history data
        history_data = ListeningHistoryCreate(
            track_id=track_detail['id'],
            track_name=track_detail['title'],
            artist_name=track_detail['artist'],
            album=track_detail['album'],
            duration_ms=track_detail['duration'] * 1000,  # Deezer returns seconds
            play_duration_seconds=play_duration_seconds
        )
        
        # Save to listening history
        listening_history_crud.create_listening_history(
            db=db,
            user_id=current_user.id,
            data=history_data
        )
        
        return {
            "code": 200,
            "message": "Track played and saved to history",
            "data": track_detail
        }
        
    except Exception as e:
        logger.error(f"Error playing track: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/artists")
async def search_artists(
    q: str = Query(..., description="Search query"),
    limit: int = Query(10, ge=1, le=50, description="Number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination")
):
    """
    Search for artists on Deezer
    
    - **q**: Search query string
    - **limit**: Maximum number of results (1-50, default: 10)
    - **offset**: Index of first result (default: 0)
    """
    try:
        results = await deezer_service.search_artists(q, limit, offset)
        return {
            "code": 200,
            "message": "Success",
            "data": results
        }
    except Exception as e:
        logger.error(f"Error searching artists: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/artists/{artist_id}")
async def get_artist(artist_id: str):
    """
    Get detailed information about a specific artist
    
    - **artist_id**: The Deezer ID of the artist
    """
    try:
        artist = await deezer_service.get_artist(artist_id)
        return {
            "code": 200,
            "message": "Success",
            "data": artist
        }
    except Exception as e:
        logger.error(f"Error getting artist: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/artists/{artist_id}/top")
async def get_artist_top_tracks(
    artist_id: str,
    limit: int = Query(10, ge=1, le=50, description="Number of results")
):
    """
    Get top tracks of an artist
    
    - **artist_id**: The Deezer ID of the artist
    - **limit**: Maximum number of results (1-50, default: 10)
    """
    try:
        results = await deezer_service.get_artist_top_tracks(artist_id, limit)
        return {
            "code": 200,
            "message": "Success",
            "data": results
        }
    except Exception as e:
        logger.error(f"Error getting artist top tracks: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/chart")
async def get_chart(
    limit: int = Query(10, ge=1, le=50, description="Number of results per category")
):
    """
    Get Deezer chart (top tracks and artists)
    
    - **limit**: Maximum number of results per category (1-50, default: 10)
    """
    try:
        chart = await deezer_service.get_chart(limit)
        return {
            "code": 200,
            "message": "Success",
            "data": chart
        }
    except Exception as e:
        logger.error(f"Error getting chart: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

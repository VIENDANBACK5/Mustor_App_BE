"""
Listening History API Endpoints
"""
import logging
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.database import get_db
from app.models.model_user import User
from app.models.model_listening_history import ListeningHistory
from app.schemas.sche_listening_history import (
    ListeningHistoryCreate,
    ListeningHistoryResponse,
    ListeningHistoryList
)
from app.api.api_auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/history", tags=["Listening History"])


@router.post("", response_model=ListeningHistoryResponse)
async def add_listening_history(
    data: ListeningHistoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Thêm bài hát vào lịch sử nghe nhạc
    
    **Body:**
    - track_id: Spotify track ID
    - track_name: Tên bài hát
    - artist_name: Tên nghệ sĩ
    - album: Tên album (optional)
    - duration_ms: Độ dài bài hát (ms, optional)
    - play_duration_seconds: Thời gian đã nghe (s, optional)
    """
    history_entry = ListeningHistory(
        user_id=current_user.id,
        track_id=data.track_id,
        track_name=data.track_name,
        artist_name=data.artist_name,
        album_name=data.album,  # Map album to album_name column
        duration_ms=data.duration_ms,
        play_duration_seconds=data.play_duration_seconds
    )
    
    db.add(history_entry)
    db.commit()
    db.refresh(history_entry)
    
    logger.info(f"Added listening history for user {current_user.username}: {data.track_name}")
    
    return history_entry


@router.get("", response_model=ListeningHistoryList)
async def get_listening_history(
    limit: int = Query(20, ge=1, le=100, description="Số lượng kết quả"),
    offset: int = Query(0, ge=0, description="Vị trí bắt đầu"),
    track_id: Optional[str] = Query(None, description="Lọc theo track ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lấy lịch sử nghe nhạc của user
    
    **Query Params:**
    - limit: Số lượng kết quả (1-100, mặc định 20)
    - offset: Vị trí bắt đầu (mặc định 0)
    - track_id: Lọc theo track ID cụ thể (optional)
    
    **Sắp xếp:** Mới nhất trước
    """
    query = db.query(ListeningHistory).filter(ListeningHistory.user_id == current_user.id)
    
    # Filter by track_id if provided
    if track_id:
        query = query.filter(ListeningHistory.track_id == track_id)
    
    # Get total count
    total = query.count()
    
    # Get paginated results (newest first)
    history = query.order_by(desc(ListeningHistory.listened_at)).offset(offset).limit(limit).all()
    
    return ListeningHistoryList(
        history=history,
        total=total,
        limit=limit,
        offset=offset
    )


@router.get("/stats")
async def get_listening_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Thống kê lịch sử nghe nhạc
    
    **Trả về:**
    - total_tracks: Tổng số lần nghe
    - unique_tracks: Số bài hát unique
    - top_tracks: Top 10 bài hát nghe nhiều nhất
    - top_artists: Top 10 nghệ sĩ nghe nhiều nhất
    """
    from sqlalchemy import func
    
    # Total listening count
    total_tracks = db.query(ListeningHistory).filter(
        ListeningHistory.user_id == current_user.id
    ).count()
    
    # Unique tracks count
    unique_tracks = db.query(func.count(func.distinct(ListeningHistory.track_id))).filter(
        ListeningHistory.user_id == current_user.id
    ).scalar()
    
    # Top 10 most played tracks
    top_tracks = db.query(
        ListeningHistory.track_id,
        ListeningHistory.track_name,
        ListeningHistory.artist_name,
        func.count(ListeningHistory.id).label('play_count')
    ).filter(
        ListeningHistory.user_id == current_user.id
    ).group_by(
        ListeningHistory.track_id,
        ListeningHistory.track_name,
        ListeningHistory.artist_name
    ).order_by(
        desc('play_count')
    ).limit(10).all()
    
    # Top 10 most listened artists
    top_artists = db.query(
        ListeningHistory.artist_name,
        func.count(ListeningHistory.id).label('play_count')
    ).filter(
        ListeningHistory.user_id == current_user.id
    ).group_by(
        ListeningHistory.artist_name
    ).order_by(
        desc('play_count')
    ).limit(10).all()
    
    return {
        "total_tracks": total_tracks,
        "unique_tracks": unique_tracks,
        "top_tracks": [
            {
                "track_id": t.track_id,
                "track_name": t.track_name,
                "artist_name": t.artist_name,
                "play_count": t.play_count
            } for t in top_tracks
        ],
        "top_artists": [
            {
                "artist_name": a.artist_name,
                "play_count": a.play_count
            } for a in top_artists
        ]
    }

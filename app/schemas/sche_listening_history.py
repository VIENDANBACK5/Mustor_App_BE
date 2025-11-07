"""
Listening History Schemas
"""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class ListeningHistoryCreate(BaseModel):
    """Schema for creating listening history entry"""
    track_id: str
    track_name: str
    artist_name: str
    album: Optional[str] = None
    duration_ms: Optional[int] = None
    play_duration_seconds: Optional[int] = None


class ListeningHistoryResponse(BaseModel):
    """Schema for listening history response"""
    id: int
    track_id: str
    track_name: str
    artist_name: str
    album: Optional[str] = None
    duration_ms: Optional[int] = None
    listened_at: datetime
    play_duration_seconds: Optional[int] = None
    
    class Config:
        from_attributes = True


class ListeningHistoryList(BaseModel):
    """Schema for list of listening history"""
    history: list[ListeningHistoryResponse]
    total: int
    limit: int
    offset: int

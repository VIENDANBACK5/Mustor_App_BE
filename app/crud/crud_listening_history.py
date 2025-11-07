"""
CRUD operations for Listening History
"""
from sqlalchemy.orm import Session
from app.models.model_listening_history import ListeningHistory
from app.schemas.sche_listening_history import ListeningHistoryCreate


class CRUDListeningHistory:
    """CRUD operations for listening history"""
    
    def create_listening_history(
        self,
        db: Session,
        user_id: int,
        data: ListeningHistoryCreate
    ) -> ListeningHistory:
        """
        Create a new listening history entry
        """
        history_entry = ListeningHistory(
            user_id=user_id,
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
        
        return history_entry


listening_history_crud = CRUDListeningHistory()

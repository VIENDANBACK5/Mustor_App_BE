"""
Deezer Service - No Authentication Required
Handles interactions with Deezer Public API
"""
import logging
from typing import List, Dict, Optional
import requests

logger = logging.getLogger(__name__)


class DeezerService:
    """Service for handling Deezer API interactions - Public API, no auth needed"""
    
    BASE_URL = "https://api.deezer.com"
    
    async def search_tracks(
        self, 
        query: str, 
        limit: int = 10,
        offset: int = 0
    ) -> Dict:
        """
        Search for tracks on Deezer
        
        Args:
            query: Search query string
            limit: Maximum number of results to return
            offset: Index of the first result to return
            
        Returns:
            Dict containing search results
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/search",
                params={
                    "q": query,
                    "limit": limit,
                    "index": offset
                },
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            # Transform to our format
            tracks = []
            for item in data.get('data', []):
                track_info = {
                    'id': str(item['id']),
                    'title': item['title'],
                    'artist': item['artist']['name'],
                    'artist_id': str(item['artist']['id']),
                    'album': item['album']['title'],
                    'album_id': str(item['album']['id']),
                    'duration': item['duration'],
                    'preview_url': item.get('preview'),
                    'cover_url': item['album'].get('cover_medium'),
                    'link': item.get('link')
                }
                tracks.append(track_info)
            
            return {
                'tracks': tracks,
                'total': data.get('total', 0)
            }
            
        except Exception as e:
            logger.error(f"Error searching tracks on Deezer: {str(e)}")
            raise Exception(f"Failed to search tracks: {str(e)}")
    
    async def get_track(self, track_id: str) -> Dict:
        """
        Get detailed information about a specific track
        
        Args:
            track_id: Deezer track ID
            
        Returns:
            Dict containing track details
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/track/{track_id}",
                timeout=10
            )
            response.raise_for_status()
            track = response.json()
            
            return {
                'id': str(track['id']),
                'title': track['title'],
                'artist': track['artist']['name'],
                'artist_id': str(track['artist']['id']),
                'album': track['album']['title'],
                'album_id': str(track['album']['id']),
                'duration': track['duration'],
                'rank': track.get('rank', 0),
                'preview_url': track.get('preview'),
                'cover_url': track['album'].get('cover_medium'),
                'cover_xl': track['album'].get('cover_xl'),
                'link': track.get('link'),
                'release_date': track['album'].get('release_date')
            }
            
        except Exception as e:
            logger.error(f"Error getting track from Deezer: {str(e)}")
            raise Exception(f"Failed to get track: {str(e)}")
    
    async def search_artists(
        self, 
        query: str, 
        limit: int = 10,
        offset: int = 0
    ) -> Dict:
        """
        Search for artists on Deezer
        
        Args:
            query: Search query string
            limit: Maximum number of results to return
            offset: Index of the first result to return
            
        Returns:
            Dict containing search results
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/search/artist",
                params={
                    "q": query,
                    "limit": limit,
                    "index": offset
                },
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            artists = []
            for item in data.get('data', []):
                artist_info = {
                    'id': str(item['id']),
                    'name': item['name'],
                    'picture_url': item.get('picture_medium'),
                    'nb_album': item.get('nb_album', 0),
                    'nb_fan': item.get('nb_fan', 0),
                    'link': item.get('link')
                }
                artists.append(artist_info)
            
            return {
                'artists': artists,
                'total': data.get('total', 0)
            }
            
        except Exception as e:
            logger.error(f"Error searching artists on Deezer: {str(e)}")
            raise Exception(f"Failed to search artists: {str(e)}")
    
    async def get_artist(self, artist_id: str) -> Dict:
        """
        Get detailed information about a specific artist
        
        Args:
            artist_id: Deezer artist ID
            
        Returns:
            Dict containing artist details
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/artist/{artist_id}",
                timeout=10
            )
            response.raise_for_status()
            artist = response.json()
            
            return {
                'id': str(artist['id']),
                'name': artist['name'],
                'picture_url': artist.get('picture_medium'),
                'picture_xl': artist.get('picture_xl'),
                'nb_album': artist.get('nb_album', 0),
                'nb_fan': artist.get('nb_fan', 0),
                'link': artist.get('link')
            }
            
        except Exception as e:
            logger.error(f"Error getting artist from Deezer: {str(e)}")
            raise Exception(f"Failed to get artist: {str(e)}")
    
    async def get_artist_top_tracks(
        self, 
        artist_id: str, 
        limit: int = 10
    ) -> Dict:
        """
        Get top tracks of an artist
        
        Args:
            artist_id: Deezer artist ID
            limit: Maximum number of results to return
            
        Returns:
            Dict containing top tracks
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/artist/{artist_id}/top",
                params={"limit": limit},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            tracks = []
            for item in data.get('data', []):
                track_info = {
                    'id': str(item['id']),
                    'title': item['title'],
                    'artist': item['artist']['name'],
                    'album': item['album']['title'],
                    'duration': item['duration'],
                    'rank': item.get('rank', 0),
                    'preview_url': item.get('preview'),
                    'cover_url': item['album'].get('cover_medium'),
                    'link': item.get('link')
                }
                tracks.append(track_info)
            
            return {
                'tracks': tracks,
                'total': len(tracks)
            }
            
        except Exception as e:
            logger.error(f"Error getting artist top tracks from Deezer: {str(e)}")
            raise Exception(f"Failed to get artist top tracks: {str(e)}")
    
    async def get_chart(self, limit: int = 10) -> Dict:
        """
        Get Deezer chart (top tracks, albums, artists)
        
        Args:
            limit: Maximum number of results per category
            
        Returns:
            Dict containing chart data
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/chart",
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            # Extract top tracks
            top_tracks = []
            for item in data.get('tracks', {}).get('data', [])[:limit]:
                track_info = {
                    'id': str(item['id']),
                    'title': item['title'],
                    'artist': item['artist']['name'],
                    'album': item['album']['title'],
                    'duration': item['duration'],
                    'rank': item.get('rank', 0),
                    'preview_url': item.get('preview'),
                    'cover_url': item['album'].get('cover_medium')
                }
                top_tracks.append(track_info)
            
            # Extract top artists
            top_artists = []
            for item in data.get('artists', {}).get('data', [])[:limit]:
                artist_info = {
                    'id': str(item['id']),
                    'name': item['name'],
                    'picture_url': item.get('picture_medium'),
                    'nb_fan': item.get('nb_fan', 0)
                }
                top_artists.append(artist_info)
            
            return {
                'top_tracks': top_tracks,
                'top_artists': top_artists
            }
            
        except Exception as e:
            logger.error(f"Error getting chart from Deezer: {str(e)}")
            raise Exception(f"Failed to get chart: {str(e)}")


# Create singleton instance
deezer_service = DeezerService()

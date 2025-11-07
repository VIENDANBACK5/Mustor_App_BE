"""
Music Chatbot API Endpoints
Provides intelligent music recommendations and information via chat
"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from app.services.srv_chatbot import chatbot_service
from app.api.api_auth import get_current_user
from app.models.model_user import User

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


# Request/Response Models
class ChatRequest(BaseModel):
    message: str = Field(..., description="User's message to the chatbot", min_length=1)
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Gợi ý cho tôi những bài hát buồn của Adele"
            }
        }


class FunctionCall(BaseModel):
    function: str
    arguments: Dict[str, Any]
    result: Dict[str, Any]


class ChatResponse(BaseModel):
    reply: str = Field(..., description="Chatbot's reply")
    user_id: str = Field(..., description="User ID for conversation tracking")
    function_calls: List[FunctionCall] = Field(default=[], description="Functions called during processing")
    iterations: int = Field(..., description="Number of iterations used")
    warning: Optional[str] = Field(None, description="Warning message if any")
    
    class Config:
        json_schema_extra = {
            "example": {
                "reply": "Đây là những bài hát buồn hay nhất của Adele:\n\n🎵 **Someone Like You** (ID: 916424)\n...",
                "user_id": "user123",
                "function_calls": [
                    {
                        "function": "search_tracks",
                        "arguments": {"query": "Adele sad songs", "limit": 5},
                        "result": {"total": 100, "data": []}
                    }
                ],
                "iterations": 2
            }
        }


class ClearHistoryResponse(BaseModel):
    success: bool
    message: str
    user_id: str


class ChatbotStatsResponse(BaseModel):
    active_conversations: int
    model: str
    available_functions: int
    functions: List[str]


@router.post("/chat", response_model=ChatResponse, summary="Chat with Music AI Assistant (Authenticated)")
async def chat_with_bot(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Chat with the music AI assistant (requires authentication). The bot can:
    - Search for songs and artists
    - Provide music recommendations
    - Get information about tracks and artists
    - Show trending music charts
    - Answer music-related questions
    
    The chatbot uses OpenAI with function calling to access real-time music data from Deezer.
    Conversation history is maintained per user.
    """
    try:
        # Use user ID for conversation tracking
        user_id = str(current_user.id)
        
        # Process chat message
        result = await chatbot_service.chat(
            user_id=user_id,
            message=request.message
        )
        
        return ChatResponse(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chatbot error: {str(e)}"
        )


@router.post("/chat/public", response_model=ChatResponse, summary="Chat with Music AI Assistant (Public)")
async def chat_with_bot_public(
    request: ChatRequest,
    session_id: Optional[str] = None
):
    """
    Public endpoint for chatting with the music AI assistant (no authentication required).
    
    The bot can:
    - Search for songs and artists
    - Provide music recommendations
    - Get information about tracks and artists
    - Show trending music charts
    - Answer music-related questions
    
    Provide a session_id to maintain conversation history across requests.
    If no session_id is provided, a random one will be used.
    """
    try:
        # Use session_id or generate a random one
        import uuid
        user_id = session_id or f"guest_{uuid.uuid4().hex[:8]}"
        
        # Process chat message
        result = await chatbot_service.chat(
            user_id=user_id,
            message=request.message
        )
        
        return ChatResponse(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chatbot error: {str(e)}"
        )


@router.delete("/history", response_model=ClearHistoryResponse, summary="Clear Chat History")
async def clear_chat_history(
    current_user: User = Depends(get_current_user)
):
    """
    Clear conversation history for the current user.
    This will reset the chatbot context and start a fresh conversation.
    """
    try:
        user_id = str(current_user.id)
        success = chatbot_service.clear_history(user_id)
        
        return ClearHistoryResponse(
            success=success,
            message="Chat history cleared successfully" if success else "No history found to clear",
            user_id=user_id
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clear history: {str(e)}"
        )


@router.get("/stats", response_model=ChatbotStatsResponse, summary="Get Chatbot Statistics")
async def get_chatbot_stats(
    current_user: User = Depends(get_current_user)
):
    """
    Get statistics about the chatbot service including:
    - Number of active conversations
    - AI model being used
    - Available functions
    """
    try:
        stats = chatbot_service.get_stats()
        return ChatbotStatsResponse(**stats)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get stats: {str(e)}"
        )


@router.get("/health", summary="Check Chatbot Health")
async def chatbot_health():
    """
    Check if the chatbot service is healthy and properly configured.
    """
    try:
        stats = chatbot_service.get_stats()
        return {
            "status": "healthy",
            "model": stats["model"],
            "functions_available": stats["available_functions"]
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }

"""
Schemas for Chatbot API
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional


class ChatMessage(BaseModel):
    """Schema for a single chat message"""
    role: str = Field(..., description="Role of the message sender (user/assistant/system)")
    content: str = Field(..., description="Content of the message")


class ChatRequest(BaseModel):
    """Schema for chat request"""
    message: str = Field(..., description="User's message", min_length=1)
    conversation_history: Optional[List[Dict[str, str]]] = Field(
        default=None, 
        description="Previous messages in the conversation"
    )
    system_prompt: Optional[str] = Field(
        default=None,
        description="Optional system prompt to set chatbot context"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Hello, can you help me find some music?",
                "conversation_history": [
                    {"role": "user", "content": "Hi"},
                    {"role": "assistant", "content": "Hello! How can I help you today?"}
                ],
                "system_prompt": "You are a helpful music assistant."
            }
        }


class ChatResponse(BaseModel):
    """Schema for chat response"""
    response: str = Field(..., description="Chatbot's response message")
    conversation_history: List[Dict[str, str]] = Field(
        ..., 
        description="Updated conversation history"
    )
    usage: Optional[Dict[str, int]] = Field(
        default=None,
        description="Token usage information"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "response": "Of course! I'd be happy to help you find some music. What kind of music are you interested in?",
                "conversation_history": [
                    {"role": "user", "content": "Hello, can you help me find some music?"},
                    {"role": "assistant", "content": "Of course! I'd be happy to help you find some music..."}
                ],
                "usage": {
                    "prompt_tokens": 25,
                    "completion_tokens": 20,
                    "total_tokens": 45
                }
            }
        }

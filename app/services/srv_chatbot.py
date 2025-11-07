"""
Music Chatbot Service using OpenAI and Deezer API
Handles intelligent music recommendations and information retrieval
"""
import json
import logging
from typing import List, Dict, Any, Optional
from openai import OpenAI
from app.core.config import settings
from app.services.srv_deezer import deezer_service

logger = logging.getLogger(__name__)


class MusicChatbotService:
    """Service for music chatbot with OpenAI function calling and Deezer integration"""
    
    def __init__(self):
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not configured")
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL or "gpt-4o"
        self.conversation_history: Dict[str, List[Dict]] = {}
        
        # Define tools/functions for OpenAI to call
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "search_tracks",
                    "description": "Search for music tracks by name, artist, or keywords. Use this when user asks for songs, music recommendations, or specific tracks.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The search query (song name, artist name, or keywords)"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Number of results to return (default: 5)",
                                "default": 5
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_track_details",
                    "description": "Get detailed information about a specific track by its ID",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "track_id": {
                                "type": "integer",
                                "description": "The Deezer track ID"
                            }
                        },
                        "required": ["track_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_artists",
                    "description": "Search for music artists by name. Use this when user asks about musicians, singers, or bands.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The artist name to search for"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Number of results to return (default: 5)",
                                "default": 5
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_artist_info",
                    "description": "Get detailed information about a specific artist including their bio and stats",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "artist_id": {
                                "type": "integer",
                                "description": "The Deezer artist ID"
                            }
                        },
                        "required": ["artist_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_artist_top_tracks",
                    "description": "Get the top/popular tracks of an artist",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "artist_id": {
                                "type": "integer",
                                "description": "The Deezer artist ID"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Number of tracks to return (default: 10)",
                                "default": 10
                            }
                        },
                        "required": ["artist_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_music_chart",
                    "description": "Get the current music charts with top trending tracks and artists",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "limit": {
                                "type": "integer",
                                "description": "Number of items to return (default: 10)",
                                "default": 10
                            }
                        }
                    }
                }
            }
        ]
    
    async def execute_function(self, function_name: str, arguments: Dict) -> str:
        """Execute the requested function and return results"""
        try:
            if function_name == "search_tracks":
                result = await deezer_service.search_tracks(
                    query=arguments["query"],
                    limit=arguments.get("limit", 5)
                )
                return json.dumps(result, ensure_ascii=False)
            
            elif function_name == "get_track_details":
                result = await deezer_service.get_track(track_id=arguments["track_id"])
                return json.dumps(result, ensure_ascii=False)
            
            elif function_name == "search_artists":
                result = await deezer_service.search_artists(
                    query=arguments["query"],
                    limit=arguments.get("limit", 5)
                )
                return json.dumps(result, ensure_ascii=False)
            
            elif function_name == "get_artist_info":
                result = await deezer_service.get_artist(artist_id=arguments["artist_id"])
                return json.dumps(result, ensure_ascii=False)
            
            elif function_name == "get_artist_top_tracks":
                result = await deezer_service.get_artist_top_tracks(
                    artist_id=arguments["artist_id"],
                    limit=arguments.get("limit", 10)
                )
                return json.dumps(result, ensure_ascii=False)
            
            elif function_name == "get_music_chart":
                result = await deezer_service.get_chart(limit=arguments.get("limit", 10))
                return json.dumps(result, ensure_ascii=False)
            
            else:
                return json.dumps({"error": f"Unknown function: {function_name}"})
                
        except Exception as e:
            logger.error(f"Error executing function {function_name}: {str(e)}")
            return json.dumps({"error": str(e)})
    
    def get_conversation_history(self, user_id: str) -> List[Dict]:
        """Get or initialize conversation history for a user"""
        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = [
                {
                    "role": "system",
                    "content": """Bạn là một trợ lý âm nhạc thông minh và thân thiện tên là Music Assistant.

Nhiệm vụ của bạn:
- Gợi ý nhạc phù hợp với sở thích người dùng
- Cung cấp thông tin về nghệ sĩ, ca sĩ, ban nhạc
- Tìm kiếm bài hát theo yêu cầu
- Giới thiệu các bài hát hot, trending
- Trò chuyện về âm nhạc một cách tự nhiên

Lưu ý quan trọng:
- Trả lời bằng tiếng Việt
- Thân thiện, nhiệt tình, có cảm xúc
- Sử dụng các function tools để tìm kiếm thông tin thực tế từ Deezer
- Khi giới thiệu bài hát, luôn nêu rõ: Tên bài, Nghệ sĩ, và ID (để người dùng có thể nghe)
- Format thông tin rõ ràng, dễ đọc (dùng emoji 🎵🎤🎧 khi phù hợp)
- Nếu không tìm thấy, gợi ý các lựa chọn tương tự
- Giải thích ngắn gọn về bài hát/nghệ sĩ nếu có thể

LƯU Ý: Deezer API không cung cấp lyrics. Nếu người dùng hỏi về lời bài hát, hãy lịch sự giải thích rằng bạn không có quyền truy cập lyrics, nhưng có thể cung cấp thông tin khác về bài hát."""
                }
            ]
        return self.conversation_history[user_id]
    
    async def chat(
        self,
        user_id: str,
        message: str,
        max_iterations: int = 5
    ) -> Dict[str, Any]:
        """
        Handle chat conversation with function calling
        
        Args:
            user_id: Unique user identifier to maintain conversation context
            message: User's message
            max_iterations: Maximum number of function calls to prevent infinite loops
            
        Returns:
            Dict with reply, function_calls, and metadata
        """
        try:
            # Get conversation history
            messages = self.get_conversation_history(user_id)
            
            # Add user message
            messages.append({"role": "user", "content": message})
            
            function_calls = []
            iteration = 0
            
            while iteration < max_iterations:
                iteration += 1
                
                # Call OpenAI API
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=self.tools,
                    tool_choice="auto",
                    temperature=0.7
                )
                
                assistant_message = response.choices[0].message
                
                # Check if function calling is needed
                if assistant_message.tool_calls:
                    # Add assistant message with tool calls
                    messages.append({
                        "role": "assistant",
                        "content": assistant_message.content,
                        "tool_calls": [
                            {
                                "id": tool_call.id,
                                "type": "function",
                                "function": {
                                    "name": tool_call.function.name,
                                    "arguments": tool_call.function.arguments
                                }
                            }
                            for tool_call in assistant_message.tool_calls
                        ]
                    })
                    
                    # Execute each function call
                    for tool_call in assistant_message.tool_calls:
                        function_name = tool_call.function.name
                        function_args = json.loads(tool_call.function.arguments)
                        
                        # Execute function
                        function_result = await self.execute_function(function_name, function_args)
                        
                        # Record function call
                        function_calls.append({
                            "function": function_name,
                            "arguments": function_args,
                            "result": json.loads(function_result)
                        })
                        
                        # Add function result to messages
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "name": function_name,
                            "content": function_result
                        })
                else:
                    # No more function calls, we have the final response
                    final_reply = assistant_message.content or "Xin lỗi, tôi không thể trả lời câu hỏi này."
                    
                    # Add assistant's final message to history
                    messages.append({
                        "role": "assistant",
                        "content": final_reply
                    })
                    
                    # Trim history if too long (keep system message + last 20 messages)
                    if len(messages) > 21:
                        self.conversation_history[user_id] = [messages[0]] + messages[-20:]
                    
                    return {
                        "reply": final_reply,
                        "function_calls": function_calls,
                        "iterations": iteration,
                        "user_id": user_id
                    }
            
            # Max iterations reached
            return {
                "reply": "Xin lỗi, tôi cần nhiều thông tin hơn để trả lời. Bạn có thể hỏi cụ thể hơn được không?",
                "function_calls": function_calls,
                "iterations": iteration,
                "user_id": user_id,
                "warning": "Max iterations reached"
            }
            
        except Exception as e:
            logger.error(f"Error in chat: {str(e)}")
            raise Exception(f"Failed to process chat: {str(e)}")
    
    def clear_history(self, user_id: str) -> bool:
        """Clear conversation history for a user"""
        if user_id in self.conversation_history:
            del self.conversation_history[user_id]
            return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get chatbot statistics"""
        return {
            "active_conversations": len(self.conversation_history),
            "model": self.model,
            "available_functions": len(self.tools),
            "functions": [tool["function"]["name"] for tool in self.tools]
        }


# Create singleton instance
chatbot_service = MusicChatbotService()

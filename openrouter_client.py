"""
OpenRouter API Client for INTELLICT AI
Handles communication with the Qwen3 Coder model via OpenRouter.
"""

import httpx
from typing import Generator, Optional, List, Dict, Any
import json
from config import OPENROUTER_API_KEY, OPENROUTER_API_URL, MODEL_NAME, SYSTEM_PROMPT


class OpenRouterClient:
    """Client for interacting with OpenRouter API."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or OPENROUTER_API_KEY
        self.api_url = OPENROUTER_API_URL
        self.model = MODEL_NAME
        self.system_prompt = SYSTEM_PROMPT
        
    def is_configured(self) -> bool:
        """Check if API key is configured."""
        return bool(self.api_key and self.api_key.strip())
    
    def _get_headers(self) -> dict:
        """Get request headers."""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://intellict-ai.replit.app",
            "X-Title": "INTELLICT AI"
        }
    
    def _build_messages(self, user_message: str, conversation_history: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
        """Build messages array for API request."""
        messages = [{"role": "system", "content": self.system_prompt}]
        
        if conversation_history:
            messages.extend(conversation_history)
        
        messages.append({"role": "user", "content": user_message})
        return messages
    
    def chat(self, user_message: str, conversation_history: Optional[List[Dict[str, Any]]] = None) -> str:
        """
        Send a message and get a response (non-streaming).
        
        Args:
            user_message: The user's query
            conversation_history: Previous messages in the conversation
            
        Returns:
            The assistant's response text
        """
        if not self.is_configured():
            return "Error: OpenRouter API key is not configured. Please add your OPENROUTER_API_KEY to the secrets."
        
        messages = self._build_messages(user_message, conversation_history)
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 8000
        }
        
        try:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(
                    self.api_url,
                    headers=self._get_headers(),
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                if "choices" in data and len(data["choices"]) > 0:
                    return data["choices"][0]["message"]["content"]
                else:
                    return "Error: No response received from the model."
                    
        except httpx.TimeoutException:
            return "Error: Request timed out. Please try again."
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                return "Error: Invalid API key. Please check your OPENROUTER_API_KEY."
            elif e.response.status_code == 429:
                return "Error: Rate limit exceeded. Please wait a moment and try again."
            else:
                return f"Error: HTTP {e.response.status_code} - {e.response.text}"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def chat_stream(self, user_message: str, conversation_history: Optional[List[Dict[str, Any]]] = None) -> Generator[str, None, None]:
        """
        Send a message and stream the response.
        
        Args:
            user_message: The user's query
            conversation_history: Previous messages in the conversation
            
        Yields:
            Chunks of the assistant's response
        """
        if not self.is_configured():
            yield "Error: OpenRouter API key is not configured. Please add your OPENROUTER_API_KEY to the secrets."
            return
        
        messages = self._build_messages(user_message, conversation_history)
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 8000,
            "stream": True
        }
        
        try:
            with httpx.Client(timeout=120.0) as client:
                with client.stream(
                    "POST",
                    self.api_url,
                    headers=self._get_headers(),
                    json=payload
                ) as response:
                    response.raise_for_status()
                    
                    for line in response.iter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]
                            if data_str.strip() == "[DONE]":
                                break
                            try:
                                data = json.loads(data_str)
                                if "choices" in data and len(data["choices"]) > 0:
                                    delta = data["choices"][0].get("delta", {})
                                    content = delta.get("content", "")
                                    if content:
                                        yield content
                            except json.JSONDecodeError:
                                continue
                                
        except httpx.TimeoutException:
            yield "Error: Request timed out. Please try again."
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                yield "Error: Invalid API key. Please check your OPENROUTER_API_KEY."
            elif e.response.status_code == 429:
                yield "Error: Rate limit exceeded. Please wait a moment and try again."
            else:
                yield f"Error: HTTP {e.response.status_code}"
        except Exception as e:
            yield f"Error: {str(e)}"


def get_client(api_key: Optional[str] = None) -> OpenRouterClient:
    """Factory function to get an OpenRouter client instance."""
    return OpenRouterClient(api_key)

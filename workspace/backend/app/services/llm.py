
import os
from typing import List, Dict, Any, Optional
import openai
from app.core.config import settings

class LLMService:
    def __init__(self):
        # In a real app, use settings.OPENAI_API_KEY
        # forcing mock if key not present for safety in this environment
        self.api_key = os.getenv("OPENAI_API_KEY") 
        self.client = openai.OpenAI(api_key=self.api_key) if self.api_key else None

    def chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        model: str = "gpt-4-turbo-preview",
        temperature: float = 0.7
    ) -> str:
        if not self.client:
            return self._mock_response(messages)

        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"LLM Error: {e}")
            return f"Error regenerating thought: {str(e)}"

    def _mock_response(self, messages: List[Dict[str, str]]) -> str:
        """Fallback mock response when no API key is present."""
        last_user_msg = messages[-1]["content"]
        return f"[MOCK THOUGHT] based on input: '{last_user_msg[:50]}...'. I recommend analyzing the campaign data further."

llm_service = LLMService()

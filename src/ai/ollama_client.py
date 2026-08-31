"""
Ollama client for Guardian
"""

import requests
from typing import Optional


class OllamaClient:
    """Client for interacting with Ollama API"""
    
    def __init__(self, config):
        self.config = config
    
    def generate(self, prompt: str) -> Optional[str]:
        """Generate response from Ollama"""
        try:
            response = requests.post(
                self.config.url,
                json={
                    "model": self.config.model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": self.config.temperature,
                    "max_tokens": self.config.max_tokens
                },
                timeout=self.config.timeout
            )
            
            if response.status_code == 200:
                return response.json().get("response", "No response")
            return None
        except:
            return None
    
    def is_running(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(
                "http://localhost:11434/api/tags",
                timeout=2
            )
            return response.status_code == 200
        except:
            return False

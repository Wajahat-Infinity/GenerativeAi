import requests
import json
from typing import Dict, Any
from config.settings import OLLAMA_BASE_URL, OLLAMA_MODEL, MAX_RETRIES, TIMEOUT

class OllamaClient:
    def __init__(self):
        self.base_url = OLLAMA_BASE_URL
        self.model = OLLAMA_MODEL
        
    def generate_text(self, prompt: str, temperature: float = 0.7, max_tokens: int = 2000) -> str:
        """Generate text using TinyLlama via Ollama"""
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        for attempt in range(MAX_RETRIES):
            try:
                response = requests.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=TIMEOUT
                )
                response.raise_for_status()
                return response.json()["response"]
                
            except requests.exceptions.RequestException as e:
                if attempt == MAX_RETRIES - 1:
                    raise Exception(f"Failed to generate text after {MAX_RETRIES} attempts: {str(e)}")
                continue
    
    def generate_outline(self, title: str, notes: str) -> str:
        """Generate book outline"""
        prompt = f"""
        You are an expert book writer. Generate a detailed chapter outline for a book titled: "{title}"
        
        Author Notes: {notes}
        
        Please provide a comprehensive outline with 8-12 chapters. For each chapter, include:
        1. Chapter title
        2. 3-5 key points or sections
        3. Brief description of what the chapter will cover
        
        Format the outline clearly with chapter numbers and bullet points.
        """
        
        return self.generate_text(prompt, temperature=0.8)
    
    def generate_chapter(self, title: str, outline: str, chapter_number: int, previous_summaries: str = "") -> str:
        """Generate a specific chapter"""
        prompt = f"""
        Write Chapter {chapter_number} for the book titled: "{title}"
        
        Book Outline: {outline}
        
        Previous Chapters Summary: {previous_summaries}
        
        Write a comprehensive, well-structured chapter that:
        1. Follows the outline structure
        2. Maintains consistent tone and style
        3. Provides valuable content for readers
        4. Is approximately 1500-2000 words
        
        Focus on quality and coherence with previous chapters.
        """
        
        return self.generate_text(prompt, temperature=0.7)
    
    def summarize_chapter(self, chapter_content: str) -> str:
        """Summarize a chapter for context chaining"""
        prompt = f"""
        Summarize the following chapter content in 3-5 bullet points. Focus on key ideas, main arguments, and important information:
        
        {chapter_content}
        
        Provide a concise summary that captures the essence of the chapter.
        """
        
        return self.generate_text(prompt, temperature=0.3, max_tokens=500)
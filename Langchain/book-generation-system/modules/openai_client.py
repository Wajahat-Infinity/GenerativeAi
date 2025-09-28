from typing import Dict, Any
from openai import OpenAI
from config.settings import OPENAI_API_KEY, OPENAI_MODEL, MAX_RETRIES, TIMEOUT


class OpenAIClient:
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = OPENAI_MODEL

    def _chat(self, system: str, user: str, temperature: float = 0.7, max_tokens: int = 2000) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content or ""

    def generate_text(self, prompt: str, temperature: float = 0.7, max_tokens: int = 2000) -> str:
        return self._chat("You are a helpful writing assistant.", prompt, temperature, max_tokens)

    def generate_outline(self, title: str, notes: str) -> str:
        system = "You are an expert book writer and structuring editor."
        user = f"""
        Generate a detailed chapter outline for a book titled: "{title}"

        Author Notes: {notes}

        Provide 8-12 chapters. For each chapter, include:
        1) Chapter title
        2) 3-5 key points or sections
        3) A brief description

        Format clearly with chapter numbers and bullet points.
        """
        return self._chat(system, user, temperature=0.8, max_tokens=1200)

    def generate_chapter(self, title: str, outline: str, chapter_number: int, previous_summaries: str = "") -> str:
        system = "You are a senior book ghostwriter who writes coherent long-form chapters."
        user = f"""
        Write Chapter {chapter_number} for the book titled: "{title}"

        Book Outline:
        {outline}

        Previous Chapters Summary:
        {previous_summaries}

        Requirements:
        - Follow the outline structure
        - Maintain consistent tone and style
        - Provide high-quality content
        - Approximately 1500-2000 words
        """
        return self._chat(system, user, temperature=0.7, max_tokens=2000)

    def summarize_chapter(self, chapter_content: str) -> str:
        system = "You produce crisp, faithful summaries."
        user = f"""
        Summarize the following chapter content in 3-5 bullet points. Focus on key ideas and important information:

        {chapter_content}
        """
        return self._chat(system, user, temperature=0.3, max_tokens=400)



from typing import Dict, Any, List
from config.settings import LLM_PROVIDER
from modules.ollama_client import OllamaClient  # kept for optional local model
from modules.openai_client import OpenAIClient
from modules.supabase_client import SupabaseClient
from modules.file_processor import FileProcessor
import time

class BookGenerator:
    def __init__(self):
        # Choose LLM provider with automatic fallback to Ollama on failure
        self.current_provider = None
        self.llm = None
        if LLM_PROVIDER == "openai":
            try:
                self.llm = OpenAIClient()
                self.current_provider = "openai"
            except Exception:
                # Fallback to local Ollama (TinyLlama)
                self.llm = OllamaClient()
                self.current_provider = "ollama"
        else:
            # Default fallback to Ollama if configured explicitly
            self.llm = OllamaClient()
            self.current_provider = "ollama"
        self.supabase = SupabaseClient()
    
    def process_book_project(self, title: str, notes: str) -> Dict[str, Any]:
        """Main method to process a book project"""
        
        # Step 1: Create book project
        book_id = self.supabase.save_book_project(title, notes)
        print(f"Created book project: {book_id}")
        
        # Step 2: Generate outline
        try:
            outline = self.llm.generate_outline(title, notes)
        except Exception:
            # Switch to Ollama locally if OpenAI path fails at runtime
            self.llm = OllamaClient()
            self.current_provider = "ollama"
            outline = self.llm.generate_outline(title, notes)
        self.supabase.save_outline(book_id, outline)
        print("Generated outline")
        
        # Step 3: Generate chapters (proceed by default - gating can be applied via n8n)
        chapters = self._generate_chapters(book_id, title, outline)
        
        # Step 4: Compile final book
        final_book = self._compile_book(chapters)
        # Save DOCX output locally
        safe_title = title.replace(" ", "_")
        docx_path = f"data/{safe_title}.docx"
        FileProcessor.save_to_docx(final_book, docx_path)
        # Optional: flag ready and final status
        self.supabase.set_final_review_status(book_id, "no_notes_needed")
        self.supabase.set_book_output_status(book_id, "ready")
        
        self.supabase.update_book_status(book_id, "completed")
        
        return {
            "book_id": book_id,
            "title": title,
            "outline": outline,
            "chapters": chapters,
            "final_book": final_book,
            "final_docx_path": docx_path
        }
    
    def _generate_chapters(self, book_id: str, title: str, outline: str) -> List[Dict]:
        """Generate all chapters with context chaining"""
        chapters = []
        
        # Estimate number of chapters from outline (simplified)
        num_chapters = 8  # Default, could be parsed from outline
        
        for chapter_num in range(1, num_chapters + 1):
            print(f"Generating chapter {chapter_num}/{num_chapters}")
            
            # Get summaries of previous chapters
            previous_summaries = self.supabase.get_previous_summaries(book_id, chapter_num)
            
            # Generate chapter content
            try:
                chapter_content = self.llm.generate_chapter(
                title, outline, chapter_num, previous_summaries
                )
            except Exception:
                # If provider fails mid-run, fallback to Ollama and retry once
                self.llm = OllamaClient()
                self.current_provider = "ollama"
                chapter_content = self.llm.generate_chapter(
                    title, outline, chapter_num, previous_summaries
                )
            
            # Generate chapter summary
            try:
                chapter_summary = self.llm.summarize_chapter(chapter_content)
            except Exception:
                self.llm = OllamaClient()
                self.current_provider = "ollama"
                chapter_summary = self.llm.summarize_chapter(chapter_content)
            
            # Save to database
            self.supabase.save_chapter(book_id, chapter_num, chapter_content, chapter_summary)
            
            chapters.append({
                "number": chapter_num,
                "content": chapter_content,
                "summary": chapter_summary
            })
            
            # Add delay to avoid overwhelming the model
            time.sleep(2)
        
        return chapters
    
    def _compile_book(self, chapters: List[Dict]) -> str:
        """Compile chapters into final book format"""
        book_content = ""
        
        for chapter in chapters:
            book_content += f"Chapter {chapter['number']}\n\n"
            book_content += chapter['content']
            book_content += "\n\n" + "="*50 + "\n\n"
        
        return book_content
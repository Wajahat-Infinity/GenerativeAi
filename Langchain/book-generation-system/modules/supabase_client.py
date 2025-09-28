from supabase import create_client
from config.settings import SUPABASE_URL, SUPABASE_KEY
from typing import Dict, Any, List

class SupabaseClient:
    def __init__(self):
        self.client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    def create_tables(self):
        """Create necessary tables in Supabase"""
        # This would typically be done via SQL in Supabase dashboard
        pass
    
    def save_book_project(self, title: str, notes: str) -> str:
        """Save new book project"""
        data = {
            "title": title,
            "notes_on_outline_before": notes,
            "status": "outline_pending"
        }
        
        result = self.client.table("books").insert(data).execute()
        return result.data[0]["id"] if result.data else None
    
    def save_outline(self, book_id: str, outline: str, notes: str = ""):
        """Save generated outline"""
        data = {
            "outline": outline,
            "notes_on_outline_after": notes,
            "status_outline_notes": "no_notes_needed" if not notes else "yes",
            "status": "chapters_pending",
            "chapter_notes_status": "no_notes_needed"
        }
        
        self.client.table("books").update(data).eq("id", book_id).execute()
    
    def save_chapter(self, book_id: str, chapter_number: int, content: str, summary: str):
        """Save chapter content and summary"""
        data = {
            "book_id": book_id,
            "chapter_number": chapter_number,
            "content": content,
            "summary": summary
        }
        
        self.client.table("chapters").insert(data).execute()
    
    def get_previous_summaries(self, book_id: str, current_chapter: int) -> str:
        """Get summaries of previous chapters for context"""
        result = self.client.table("chapters")\
            .select("summary")\
            .eq("book_id", book_id)\
            .lt("chapter_number", current_chapter)\
            .execute()
        
        summaries = [chapter["summary"] for chapter in result.data]
        return "\n".join(summaries)
    
    def update_book_status(self, book_id: str, status: str):
        """Update book status"""
        self.client.table("books").update({"status": status}).eq("id", book_id).execute()

    def set_final_review_status(self, book_id: str, status: str):
        self.client.table("books").update({"final_review_notes_status": status}).eq("id", book_id).execute()

    def set_book_output_status(self, book_id: str, status: str):
        self.client.table("books").update({"book_output_status": status}).eq("id", book_id).execute()
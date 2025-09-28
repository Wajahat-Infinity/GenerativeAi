from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from modules.book_generator import BookGenerator
from modules.file_processor import FileProcessor
import os


class BookInput(BaseModel):
    title: Optional[str] = None
    notes: Optional[str] = None
    excel_path: Optional[str] = None  # Optional path to an Excel file for batch processing


app = FastAPI(title="Book Generation API")


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/api/generate-book")
def generate_book(payload: BookInput) -> Dict[str, Any]:
    generator = BookGenerator()

    # Single book via JSON
    if payload.title and payload.notes:
        try:
            result = generator.process_book_project(payload.title, payload.notes)
            return {"ok": True, "mode": "single", "result": result}
        except Exception as exc:
            raise HTTPException(status_code=500, detail=str(exc))

    # Batch mode via Excel path (default to data/book_input.xlsx)
    excel_path = payload.excel_path or os.path.join("data", "book_input.xlsx")
    if os.path.exists(excel_path):
        try:
            books = FileProcessor.read_excel_file(excel_path)
            responses: List[Dict[str, Any]] = []
            for book in books:
                title = str(book.get("title", "Untitled")).strip()
                notes = str(book.get("notes", "")).strip()
                if not title or not notes:
                    responses.append({
                        "title": title or "",
                        "ok": False,
                        "error": "Missing title or notes"
                    })
                    continue
                res = generator.process_book_project(title, notes)
                responses.append({"title": title, "ok": True, "result": res})
            return {"ok": True, "mode": "batch", "results": responses}
        except Exception as exc:
            raise HTTPException(status_code=500, detail=str(exc))

    raise HTTPException(status_code=400, detail="Provide title+notes or ensure data/book_input.xlsx exists.")



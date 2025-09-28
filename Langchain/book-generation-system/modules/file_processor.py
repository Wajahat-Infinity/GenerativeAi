import pandas as pd
from typing import List, Dict

class FileProcessor:
    @staticmethod
    def read_excel_file(file_path: str) -> List[Dict]:
        """Read book data from Excel file"""
        try:
            df = pd.read_excel(file_path)
            return df.to_dict('records')
        except Exception as e:
            raise Exception(f"Error reading Excel file: {str(e)}")
    
    @staticmethod
    def save_to_docx(content: str, filename: str):
        """Save content to DOCX file"""
        from docx import Document
        
        doc = Document()
        for paragraph in content.split('\n'):
            if paragraph.strip():
                doc.add_paragraph(paragraph)
        
        doc.save(filename)
        print(f"Book saved as: {filename}")
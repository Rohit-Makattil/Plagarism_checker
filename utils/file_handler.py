# utils/file_handler.py - Handle file uploads and text extraction

from fastapi import UploadFile
from pathlib import Path
import aiofiles
import PyPDF2
import docx
import os
from typing import Optional

class FileHandler:
    """Handles file uploads and text extraction from various formats"""
    
    def __init__(self, upload_dir: Path):
        self.upload_dir = upload_dir
        self.upload_dir.mkdir(exist_ok=True)
    
    async def save_file(self, file: UploadFile) -> Path:
        """Save uploaded file to uploads directory"""
        try:
            # Generate safe filename
            filename = file.filename.replace(" ", "_")
            filepath = self.upload_dir / filename
            
            # Save file asynchronously
            async with aiofiles.open(filepath, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            print(f"💾 Saved: {filepath}")
            return filepath
        except Exception as e:
            print(f"❌ Error saving file: {e}")
            raise
    
    async def extract_text(self, filepath: str) -> str:
        """Extract text from file based on extension"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        # Determine file type
        if filepath.suffix.lower() == '.txt':
            return await self._extract_from_txt(filepath)
        elif filepath.suffix.lower() == '.pdf':
            return await self._extract_from_pdf(filepath)
        elif filepath.suffix.lower() in ['.docx', '.doc']:
            return await self._extract_from_docx(filepath)
        else:
            raise ValueError(f"Unsupported file format: {filepath.suffix}")
    
    async def _extract_from_txt(self, filepath: Path) -> str:
        """Extract text from .txt file"""
        try:
            async with aiofiles.open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = await f.read()
            print(f"✅ Extracted from TXT: {len(content)} chars")
            return content
        except Exception as e:
            print(f"❌ Error extracting TXT: {e}")
            raise
    
    async def _extract_from_pdf(self, filepath: Path) -> str:
        """Extract text from .pdf file"""
        try:
            text_content = []
            
            with open(filepath, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                num_pages = len(pdf_reader.pages)
                
                for page_num in range(num_pages):
                    try:
                        page = pdf_reader.pages[page_num]
                        text = page.extract_text()
                        if text:
                            text_content.append(text)
                    except Exception as e:
                        print(f"⚠️  Error on page {page_num}: {e}")
            
            result = '\n'.join(text_content)
            print(f"✅ Extracted from PDF: {len(result)} chars from {num_pages} pages")
            return result
        except Exception as e:
            print(f"❌ Error extracting PDF: {e}")
            raise
    
    async def _extract_from_docx(self, filepath: Path) -> str:
        """Extract text from .docx file"""
        try:
            doc = docx.Document(filepath)
            
            text_content = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text)
            
            result = '\n'.join(text_content)
            print(f"✅ Extracted from DOCX: {len(result)} chars")
            return result
        except Exception as e:
            print(f"❌ Error extracting DOCX: {e}")
            raise

from typing import Dict
import PyPDF2
import docx
from io import BytesIO
from backend.utils.document_store import DocumentStore

class DocumentProcessor:
    def __init__(self):
        self.doc_store = DocumentStore()
    
    async def process_and_store(self, content: bytes, filename: str, file_type: str) -> str:
        """Process uploaded file and store content"""
        text_content = await self._extract_text(content, file_type)
        doc_id = await self.doc_store.store_document(text_content, filename, file_type)
        return doc_id
    
    async def _extract_text(self, content: bytes, file_type: str) -> str:
        """Extract text from different file formats"""
        if file_type == 'pdf':
            return self._extract_from_pdf(content)
        elif file_type == 'docx':
            return self._extract_from_docx(content)
        elif file_type in ['txt', 'md']:
            return content.decode('utf-8')
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def _extract_from_pdf(self, content: bytes) -> str:
        """Extract text from PDF"""
        pdf_file = BytesIO(content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        text = []
        for page in pdf_reader.pages:
            text.append(page.extract_text())
        
        return "\n\n".join(text)
    
    def _extract_from_docx(self, content: bytes) -> str:
        """Extract text from DOCX"""
        docx_file = BytesIO(content)
        doc = docx.Document(docx_file)
        
        text = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text.append(paragraph.text)
        
        return "\n\n".join(text)
    
    async def delete_document(self, doc_id: str):
        """Delete document"""
        await self.doc_store.delete_document(doc_id)

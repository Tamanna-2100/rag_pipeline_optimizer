import hashlib
import os
from typing import Dict, List
from datetime import datetime

class DocumentStore:
    def __init__(self, storage_path: str = "data/uploads"):
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)
        self.documents = {}
    
    async def store_document(self, content: str, filename: str, file_type: str) -> str:
        """Store document and return unique ID"""
        doc_id = self._generate_doc_id(filename, content)
        
        file_path = os.path.join(self.storage_path, f"{doc_id}.txt")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        self.documents[doc_id] = {
            'id': doc_id,
            'filename': filename,
            'file_type': file_type,
            'content': content,
            'file_path': file_path,
            'created_at': datetime.utcnow().isoformat()
        }
        
        return doc_id
    
    async def get_document(self, doc_id: str) -> Dict:
        """Retrieve document by ID"""
        if doc_id in self.documents:
            return self.documents[doc_id]
        
        # Try to load from disk
        file_path = os.path.join(self.storage_path, f"{doc_id}.txt")
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            self.documents[doc_id] = {
                'id': doc_id,
                'content': content,
                'file_path': file_path
            }
            return self.documents[doc_id]
        
        raise ValueError(f"Document {doc_id} not found")
    
    async def get_documents(self, doc_ids: List[str]) -> List[Dict]:
        """Retrieve multiple documents"""
        return [await self.get_document(doc_id) for doc_id in doc_ids]
    
    async def delete_document(self, doc_id: str):
        """Delete document from store"""
        if doc_id in self.documents:
            file_path = self.documents[doc_id].get('file_path')
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
            del self.documents[doc_id]
    
    def _generate_doc_id(self, filename: str, content: str) -> str:
        """Generate unique document ID"""
        content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        return f"{timestamp}_{content_hash}"

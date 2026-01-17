from abc import ABC, abstractmethod
from typing import List, Dict, Any
from dataclasses import dataclass
import time

@dataclass
class RAGConfig:
    chunk_size: int
    chunk_overlap: int
    embedder_name: str
    use_reranking: bool
    top_k: int = 5

class BaseRAGPipeline(ABC):
    def __init__(self, config: RAGConfig):
        self.config = config
        self.embedder = None
        self.vectorstore = None
        
    @abstractmethod
    async def setup(self):
        """Initialize embedder and vector store"""
        pass
    
    @abstractmethod
    async def index_documents(self, documents: List[str], doc_ids: List[str]):
        """Index documents into vector store"""
        pass
    
    @abstractmethod
    async def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve relevant chunks"""
        pass
    
    @abstractmethod
    async def generate_answer(self, query: str, contexts: List[str]) -> str:
        """Generate answer using retrieved contexts"""
        pass
    
    async def run(self, query: str) -> Dict[str, Any]:
        """Execute full RAG pipeline"""
        start_time = time.time()
        
        # Retrieve relevant chunks
        retrieved_docs = await self.retrieve(query)
        contexts = [doc['content'] for doc in retrieved_docs]
        
        # Generate answer
        answer = await self.generate_answer(query, contexts)
        
        latency_ms = (time.time() - start_time) * 1000
        
        return {
            'answer': answer,
            'sources': [doc.get('source', '') for doc in retrieved_docs],
            'contexts': contexts,
            'latency_ms': latency_ms,
            'num_chunks_retrieved': len(retrieved_docs)
        }

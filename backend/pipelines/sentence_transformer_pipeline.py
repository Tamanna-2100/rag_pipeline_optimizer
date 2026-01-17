from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
from langchain_openai import ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from langchain.embeddings.base import Embeddings
import numpy as np
from backend.config import get_settings
from backend.pipelines.base_pipeline import BaseRAGPipeline, RAGConfig

class SentenceTransformerEmbeddings(Embeddings):
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()
    
    def embed_query(self, text: str) -> List[float]:
        embedding = self.model.encode([text], convert_to_numpy=True)
        return embedding[0].tolist()

class SentenceTransformerPipeline(BaseRAGPipeline):
    def __init__(self, config: RAGConfig):
        super().__init__(config)
        self.settings = get_settings()
        self.llm = None
        self.reranker = None
        
    async def setup(self):
        """Initialize Sentence Transformer embedder and vector store"""
        self.embedder = SentenceTransformerEmbeddings("all-MiniLM-L6-v2")
        
        self.llm = ChatOpenAI(
            openai_api_key=self.settings.openai_api_key,
            model="gpt-3.5-turbo",
            temperature=0
        )
        
        if self.config.use_reranking:
            self.reranker = SentenceTransformer('cross-encoder/ms-marco-MiniLM-L-6-v2')
    
    async def index_documents(self, documents: List[str], doc_ids: List[str]):
        """Index documents with Sentence Transformer embeddings"""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.config.chunk_size,
            chunk_overlap=self.config.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        all_chunks = []
        for doc_content, doc_id in zip(documents, doc_ids):
            chunks = text_splitter.split_text(doc_content)
            for i, chunk in enumerate(chunks):
                all_chunks.append(
                    Document(
                        page_content=chunk,
                        metadata={"source": doc_id, "chunk_id": i}
                    )
                )
        
        self.vectorstore = FAISS.from_documents(all_chunks, self.embedder)
    
    async def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve relevant chunks with optional reranking"""
        # Initial retrieval
        k = self.config.top_k * 2 if self.config.use_reranking else self.config.top_k
        results = self.vectorstore.similarity_search(query, k=k)
        
        docs = [
            {
                'content': doc.page_content,
                'source': doc.metadata.get('source', ''),
                'chunk_id': doc.metadata.get('chunk_id', 0)
            }
            for doc in results
        ]
        
        # Rerank if enabled
        if self.config.use_reranking and self.reranker:
            pairs = [[query, doc['content']] for doc in docs]
            scores = self.reranker.predict(pairs)
            
            # Sort by reranking scores
            scored_docs = list(zip(docs, scores))
            scored_docs.sort(key=lambda x: x[1], reverse=True)
            docs = [doc for doc, _ in scored_docs[:self.config.top_k]]
        
        return docs
    
    async def generate_answer(self, query: str, contexts: List[str]) -> str:
        """Generate answer using OpenAI GPT"""
        context_text = "\n\n".join([f"Context {i+1}:\n{ctx}" for i, ctx in enumerate(contexts)])
        
        prompt = f"""Answer the question based on the following contexts. Be concise and accurate.

{context_text}

Question: {query}

Answer:"""
        
        response = await self.llm.ainvoke(prompt)
        return response.content

from typing import List, Dict, Any
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
import chromadb
from backend.config import get_settings
from backend.pipelines.base_pipeline import BaseRAGPipeline, RAGConfig

class OpenAIPipeline(BaseRAGPipeline):
    def __init__(self, config: RAGConfig):
        super().__init__(config)
        self.settings = get_settings()
        self.llm = None
        
    async def setup(self):
        """Initialize OpenAI embedder and vector store"""
        self.embedder = OpenAIEmbeddings(
            openai_api_key=self.settings.openai_api_key,
            model="text-embedding-3-small"
        )
        
        self.llm = ChatOpenAI(
            openai_api_key=self.settings.openai_api_key,
            model="gpt-3.5-turbo",
            temperature=0
        )
        
        client = chromadb.Client()
        collection_name = f"openai_{self.config.chunk_size}"
        
        self.vectorstore = Chroma(
            client=client,
            collection_name=collection_name,
            embedding_function=self.embedder
        )
    
    async def index_documents(self, documents: List[str], doc_ids: List[str]):
        """Index documents with OpenAI embeddings"""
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
        
        self.vectorstore.add_documents(all_chunks)
    
    async def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve relevant chunks using similarity search"""
        results = self.vectorstore.similarity_search(
            query,
            k=self.config.top_k
        )
        
        return [
            {
                'content': doc.page_content,
                'source': doc.metadata.get('source', ''),
                'chunk_id': doc.metadata.get('chunk_id', 0)
            }
            for doc in results
        ]
    
    async def generate_answer(self, query: str, contexts: List[str]) -> str:
        """Generate answer using OpenAI GPT"""
        context_text = "\n\n".join([f"Context {i+1}:\n{ctx}" for i, ctx in enumerate(contexts)])
        
        prompt = f"""Answer the question based on the following contexts. Be concise and accurate.

{context_text}

Question: {query}

Answer:"""
        
        response = await self.llm.ainvoke(prompt)
        return response.content

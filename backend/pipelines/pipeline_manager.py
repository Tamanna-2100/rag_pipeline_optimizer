from typing import List, Dict, Any
import asyncio
from backend.pipelines.base_pipeline import RAGConfig
from backend.pipelines.openai_pipeline import OpenAIPipeline
from backend.pipelines.sentence_transformer_pipeline import SentenceTransformerPipeline
from backend.utils.document_store import DocumentStore

class PipelineManager:
    def __init__(self):
        self.pipelines = {}
        self.doc_store = DocumentStore()
        self._initialize_pipelines()
    
    def _initialize_pipelines(self):
        """Initialize all 4 RAG pipeline configurations"""
        configs = {
            "Pipeline_A_OpenAI_512": RAGConfig(
                chunk_size=512,
                chunk_overlap=50,
                embedder_name="OpenAI",
                use_reranking=False
            ),
            "Pipeline_B_OpenAI_1024": RAGConfig(
                chunk_size=1024,
                chunk_overlap=100,
                embedder_name="OpenAI",
                use_reranking=False
            ),
            "Pipeline_C_SentenceT_512_Rerank": RAGConfig(
                chunk_size=512,
                chunk_overlap=50,
                embedder_name="SentenceTransformer",
                use_reranking=True
            ),
            "Pipeline_D_SentenceT_1024_Rerank": RAGConfig(
                chunk_size=1024,
                chunk_overlap=100,
                embedder_name="SentenceTransformer",
                use_reranking=True
            )
        }
        
        for name, config in configs.items():
            if "OpenAI" in name:
                self.pipelines[name] = {
                    'config': config,
                    'pipeline': OpenAIPipeline(config),
                    'status': 'initialized'
                }
            else:
                self.pipelines[name] = {
                    'config': config,
                    'pipeline': SentenceTransformerPipeline(config),
                    'status': 'initialized'
                }
    
    async def setup_all_pipelines(self):
        """Setup all pipelines in parallel"""
        setup_tasks = [
            self.pipelines[name]['pipeline'].setup()
            for name in self.pipelines
        ]
        await asyncio.gather(*setup_tasks)
        
        for name in self.pipelines:
            self.pipelines[name]['status'] = 'ready'
    
    async def index_documents_all(self, document_ids: List[str]):
        """Index documents in all pipelines"""
        documents = await self.doc_store.get_documents(document_ids)
        
        index_tasks = [
            self.pipelines[name]['pipeline'].index_documents(
                documents=[doc['content'] for doc in documents],
                doc_ids=document_ids
            )
            for name in self.pipelines
        ]
        await asyncio.gather(*index_tasks)
    
    async def run_pipeline(self, pipeline_name: str, question: str, document_ids: List[str]) -> Dict[str, Any]:
        """Run a specific pipeline"""
        if pipeline_name not in self.pipelines:
            raise ValueError(f"Pipeline {pipeline_name} not found")
        
        pipeline_info = self.pipelines[pipeline_name]
        
        # Setup if not ready
        if pipeline_info['status'] == 'initialized':
            await pipeline_info['pipeline'].setup()
            pipeline_info['status'] = 'ready'
        
        # Index documents if needed
        await pipeline_info['pipeline'].index_documents(
            documents=await self._get_document_contents(document_ids),
            doc_ids=document_ids
        )
        
        # Run pipeline
        result = await pipeline_info['pipeline'].run(question)
        
        # Calculate cost
        cost = self._estimate_cost(pipeline_name, result)
        
        return {
            'pipeline_name': pipeline_name,
            'answer': result['answer'],
            'sources': result['sources'],
            'latency_ms': result['latency_ms'],
            'cost_usd': cost,
            'metadata': {
                'chunk_size': pipeline_info['config'].chunk_size,
                'embedder': pipeline_info['config'].embedder_name,
                'reranking': pipeline_info['config'].use_reranking,
                'num_chunks': result['num_chunks_retrieved']
            }
        }
    
    async def _get_document_contents(self, document_ids: List[str]) -> List[str]:
        """Get document contents from store"""
        documents = await self.doc_store.get_documents(document_ids)
        return [doc['content'] for doc in documents]
    
    def _estimate_cost(self, pipeline_name: str, result: Dict[str, Any]) -> float:
        """Estimate cost based on pipeline configuration"""
        # Simplified cost model
        base_costs = {
            "Pipeline_A_OpenAI_512": 0.002,
            "Pipeline_B_OpenAI_1024": 0.0025,
            "Pipeline_C_SentenceT_512_Rerank": 0.0005,
            "Pipeline_D_SentenceT_1024_Rerank": 0.0007
        }
        
        base_cost = base_costs.get(pipeline_name, 0.001)
        num_chunks = result.get('num_chunks_retrieved', 5)
        
        return round(base_cost * (1 + num_chunks * 0.1), 4)
    
    def get_pipeline_names(self) -> List[str]:
        """Get list of all pipeline names"""
        return list(self.pipelines.keys())
    
    def get_pipeline_configs(self) -> Dict[str, Any]:
        """Get configuration details for all pipelines"""
        return {
            name: {
                'chunk_size': info['config'].chunk_size,
                'embedder': info['config'].embedder_name,
                'reranking': info['config'].use_reranking,
                'status': info['status']
            }
            for name, info in self.pipelines.items()
        }

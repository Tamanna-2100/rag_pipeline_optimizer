import pytest
from backend.pipelines.base_pipeline import RAGConfig
from backend.pipelines.pipeline_manager import PipelineManager

@pytest.mark.asyncio
async def test_pipeline_initialization():
    """Test pipeline manager initialization"""
    manager = PipelineManager()
    
    pipeline_names = manager.get_pipeline_names()
    assert len(pipeline_names) == 4
    
    configs = manager.get_pipeline_configs()
    assert len(configs) == 4

def test_rag_config():
    """Test RAG configuration"""
    config = RAGConfig(
        chunk_size=512,
        chunk_overlap=50,
        embedder_name="OpenAI",
        use_reranking=False
    )
    
    assert config.chunk_size == 512
    assert config.chunk_overlap == 50
    assert config.embedder_name == "OpenAI"
    assert config.use_reranking is False
    assert config.top_k == 5

@pytest.mark.asyncio
async def test_document_store():
    """Test document storage"""
    from backend.utils.document_store import DocumentStore
    
    store = DocumentStore()
    
    doc_id = await store.store_document(
        content="Test content",
        filename="test.txt",
        file_type="txt"
    )
    
    assert doc_id is not None
    
    doc = await store.get_document(doc_id)
    assert doc['content'] == "Test content"
    assert doc['filename'] == "test.txt"
    
    await store.delete_document(doc_id)

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_pipelines_endpoint():
    """Test pipelines info endpoint"""
    response = client.get("/pipelines")
    assert response.status_code == 200
    data = response.json()
    assert "pipelines" in data
    assert data["total_count"] == 4

def test_upload_invalid_file():
    """Test upload with invalid file type"""
    files = {"files": ("test.exe", b"fake content", "application/x-msdownload")}
    response = client.post("/upload", files=files)
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_document_processor():
    """Test document processing"""
    from backend.utils.document_processor import DocumentProcessor
    
    processor = DocumentProcessor()
    content = b"This is a test document."
    
    doc_id = await processor.process_and_store(content, "test.txt", "txt")
    assert doc_id is not None
    assert len(doc_id) > 0

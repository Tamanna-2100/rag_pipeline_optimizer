from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import asyncio
import os
from datetime import datetime

from backend.config import get_settings
from backend.pipelines.pipeline_manager import PipelineManager
from backend.evaluator.ai_evaluator import AIEvaluator
from backend.utils.document_processor import DocumentProcessor

app = FastAPI(title="RAG Pipeline Optimizer", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

settings = get_settings()
pipeline_manager = PipelineManager()
evaluator = AIEvaluator()
doc_processor = DocumentProcessor()

class QueryRequest(BaseModel):
    question: str
    document_ids: List[str]

class PipelineResult(BaseModel):
    pipeline_name: str
    answer: str
    sources: List[str]
    latency_ms: float
    cost_usd: float
    metadata: Dict[str, Any]

class EvaluationResponse(BaseModel):
    question: str
    results: List[PipelineResult]
    evaluation: Dict[str, Any]
    recommendation: str
    timestamp: str

@app.get("/")
async def root():
    return {
        "message": "RAG Pipeline Optimizer API",
        "version": "1.0.0",
        "endpoints": ["/upload", "/query", "/health"]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.post("/upload")
async def upload_documents(files: List[UploadFile] = File(...)):
    """Upload and process documents for RAG pipelines"""
    try:
        document_ids = []
        for file in files:
            file_ext = file.filename.split('.')[-1].lower()
            allowed_exts = settings.allowed_extensions.split(',')
            
            if file_ext not in allowed_exts:
                raise HTTPException(
                    status_code=400,
                    detail=f"File type .{file_ext} not allowed. Allowed: {allowed_exts}"
                )
            
            content = await file.read()
            doc_id = await doc_processor.process_and_store(
                content=content,
                filename=file.filename,
                file_type=file_ext
            )
            document_ids.append(doc_id)
        
        return {
            "message": f"Successfully uploaded {len(files)} document(s)",
            "document_ids": document_ids
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query", response_model=EvaluationResponse)
async def query_pipelines(request: QueryRequest):
    """Run question through all RAG pipelines and evaluate results"""
    try:
        # Run all pipelines in parallel
        pipeline_tasks = [
            pipeline_manager.run_pipeline(
                pipeline_name=name,
                question=request.question,
                document_ids=request.document_ids
            )
            for name in pipeline_manager.get_pipeline_names()
        ]
        
        results = await asyncio.gather(*pipeline_tasks)
        
        # Evaluate results using AI
        evaluation = await evaluator.evaluate_results(
            question=request.question,
            results=results
        )
        
        # Generate recommendation
        recommendation = evaluator.generate_recommendation(evaluation)
        
        return EvaluationResponse(
            question=request.question,
            results=results,
            evaluation=evaluation,
            recommendation=recommendation,
            timestamp=datetime.utcnow().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/pipelines")
async def get_pipeline_info():
    """Get information about available RAG pipelines"""
    return {
        "pipelines": pipeline_manager.get_pipeline_configs(),
        "total_count": len(pipeline_manager.get_pipeline_names())
    }

@app.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document from the system"""
    try:
        await doc_processor.delete_document(document_id)
        return {"message": f"Document {document_id} deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.backend_port)

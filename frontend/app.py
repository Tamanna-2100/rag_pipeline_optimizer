import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict, Any
import time

# Configuration
BACKEND_URL = "http://localhost:8000"

st.set_page_config(
    page_title="RAG Pipeline Optimizer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stAlert {
        margin-top: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

def check_backend_health():
    """Check if backend is running"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def upload_documents(files: List) -> List[str]:
    """Upload documents to backend"""
    file_data = [
        ("files", (file.name, file.getvalue(), file.type))
        for file in files
    ]
    
    response = requests.post(f"{BACKEND_URL}/upload", files=file_data)
    response.raise_for_status()
    return response.json()["document_ids"]

def query_pipelines(question: str, document_ids: List[str]) -> Dict[str, Any]:
    """Query all pipelines and get evaluation"""
    payload = {
        "question": question,
        "document_ids": document_ids
    }
    
    response = requests.post(f"{BACKEND_URL}/query", json=payload)
    response.raise_for_status()
    return response.json()

def create_comparison_chart(results: List[Dict[str, Any]]) -> go.Figure:
    """Create comparison chart for pipeline metrics"""
    pipelines = [r['pipeline_name'] for r in results]
    latencies = [r['latency_ms'] for r in results]
    costs = [r['cost_usd'] * 1000 for r in results]  # Convert to cents
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Latency (ms)',
        x=pipelines,
        y=latencies,
        yaxis='y',
        offsetgroup=1,
        marker_color='lightblue'
    ))
    
    fig.add_trace(go.Bar(
        name='Cost (cents)',
        x=pipelines,
        y=costs,
        yaxis='y2',
        offsetgroup=2,
        marker_color='lightcoral'
    ))
    
    fig.update_layout(
        title='Pipeline Performance Comparison',
        xaxis=dict(title='Pipeline'),
        yaxis=dict(title='Latency (ms)', side='left'),
        yaxis2=dict(title='Cost (cents)', side='right', overlaying='y'),
        barmode='group',
        height=400
    )
    
    return fig

def create_quality_radar(evaluation: Dict[str, Any]) -> go.Figure:
    """Create radar chart for quality metrics"""
    scores = evaluation.get('pipeline_scores', {})
    
    if not scores:
        return None
    
    fig = go.Figure()
    
    categories = ['Accuracy', 'Relevance', 'Completeness', 'Clarity']
    
    for pipeline_name, metrics in scores.items():
        values = [
            metrics.get('accuracy', 0),
            metrics.get('relevance', 0),
            metrics.get('completeness', 0),
            metrics.get('clarity', 0)
        ]
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name=pipeline_name.replace('_', ' ')
        ))
    
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
        showlegend=True,
        title='Quality Metrics Comparison',
        height=500
    )
    
    return fig

def main():
    # Header
    st.markdown('<div class="main-header">🚀 RAG Pipeline Optimizer</div>', unsafe_allow_html=True)
    st.markdown("### Find the best RAG configuration for your data")
    
    # Check backend health
    if not check_backend_health():
        st.error("⚠️ Backend server is not running. Please start the FastAPI server at http://localhost:8000")
        st.info("Run: `uvicorn backend.main:app --reload --port 8000`")
        return
    
    st.success("✅ Backend connected")
    
    # Sidebar
    with st.sidebar:
        st.header("📚 Document Upload")
        uploaded_files = st.file_uploader(
            "Upload documents",
            type=['pdf', 'txt', 'docx', 'md'],
            accept_multiple_files=True,
            help="Upload documents to test RAG pipelines"
        )
        
        st.markdown("---")
        st.markdown("### 📊 Available Pipelines")
        st.markdown("""
        - **Pipeline A**: OpenAI, 512 chunks
        - **Pipeline B**: OpenAI, 1024 chunks
        - **Pipeline C**: SentenceT, 512, Rerank
        - **Pipeline D**: SentenceT, 1024, Rerank
        """)
        
        st.markdown("---")
        st.markdown("### ℹ️ About")
        st.markdown("This tool tests 4 different RAG configurations and uses GPT-4 to evaluate which works best for your data.")
    
    # Main content
    if uploaded_files:
        st.header("📄 Documents")
        
        # Display uploaded files
        with st.expander("Uploaded Files", expanded=True):
            for file in uploaded_files:
                st.write(f"- {file.name} ({file.size / 1024:.1f} KB)")
        
        # Upload button
        if st.button("🚀 Upload Documents", type="primary"):
            with st.spinner("Uploading and processing documents..."):
                try:
                    document_ids = upload_documents(uploaded_files)
                    st.session_state['document_ids'] = document_ids
                    st.success(f"✅ Successfully uploaded {len(document_ids)} document(s)")
                except Exception as e:
                    st.error(f"❌ Upload failed: {str(e)}")
    
    # Query section
    if 'document_ids' in st.session_state:
        st.markdown("---")
        st.header("❓ Ask a Question")
        
        question = st.text_area(
            "Enter your question:",
            height=100,
            placeholder="What are the key policies regarding remote work?"
        )
        
        if st.button("🔍 Run Pipeline Comparison", type="primary", disabled=not question):
            with st.spinner("Running 4 RAG pipelines in parallel and evaluating results..."):
                try:
                    start_time = time.time()
                    result = query_pipelines(question, st.session_state['document_ids'])
                    total_time = time.time() - start_time
                    
                    st.session_state['last_result'] = result
                    st.session_state['total_time'] = total_time
                    
                    st.success(f"✅ Completed in {total_time:.2f} seconds")
                except Exception as e:
                    st.error(f"❌ Query failed: {str(e)}")
    
    # Results section
    if 'last_result' in st.session_state:
        result = st.session_state['last_result']
        
        st.markdown("---")
        st.header("📊 Results & Analysis")
        
        # Top metrics
        col1, col2, col3, col4 = st.columns(4)
        
        results_list = result['results']
        avg_latency = sum(r['latency_ms'] for r in results_list) / len(results_list)
        avg_cost = sum(r['cost_usd'] for r in results_list) / len(results_list)
        best_pipeline = result['evaluation'].get('best_pipeline', 'N/A')
        
        with col1:
            st.metric("Pipelines Tested", len(results_list))
        with col2:
            st.metric("Avg Latency", f"{avg_latency:.0f} ms")
        with col3:
            st.metric("Avg Cost", f"${avg_cost:.4f}")
        with col4:
            st.metric("Best Pipeline", best_pipeline.split('_')[1] if '_' in best_pipeline else best_pipeline)
        
        # Recommendation
        st.markdown("### 🎯 Recommendation")
        st.markdown(result['recommendation'])
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(create_comparison_chart(results_list), use_container_width=True)
        
        with col2:
            radar_chart = create_quality_radar(result['evaluation'])
            if radar_chart:
                st.plotly_chart(radar_chart, use_container_width=True)
        
        # Detailed results
        st.markdown("### 📋 Detailed Pipeline Results")
        
        for i, pipeline_result in enumerate(results_list, 1):
            with st.expander(f"Pipeline {i}: {pipeline_result['pipeline_name']}", expanded=False):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Latency", f"{pipeline_result['latency_ms']:.2f} ms")
                with col2:
                    st.metric("Cost", f"${pipeline_result['cost_usd']:.4f}")
                with col3:
                    chunks = pipeline_result['metadata'].get('num_chunks', 'N/A')
                    st.metric("Chunks Retrieved", chunks)
                
                st.markdown("**Configuration:**")
                st.json(pipeline_result['metadata'])
                
                st.markdown("**Answer:**")
                st.write(pipeline_result['answer'])
                
                if pipeline_result['sources']:
                    st.markdown("**Sources:**")
                    for source in pipeline_result['sources']:
                        st.write(f"- {source}")
        
        # Cost-Benefit Analysis Table
        st.markdown("### 💰 Cost-Benefit Analysis")
        
        cost_analysis = result['evaluation'].get('cost_analysis', {})
        rankings = cost_analysis.get('rankings', [])
        
        if rankings:
            df = pd.DataFrame(rankings)
            df = df.rename(columns={
                'pipeline': 'Pipeline',
                'quality_score': 'Quality',
                'cost_usd': 'Cost ($)',
                'latency_ms': 'Latency (ms)',
                'value_score': 'Value Score'
            })
            
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )
            
            # Highlights
            col1, col2, col3 = st.columns(3)
            with col1:
                st.info(f"**Best Value:** {cost_analysis.get('best_value', 'N/A')}")
            with col2:
                st.info(f"**Cheapest:** {cost_analysis.get('cheapest', 'N/A')}")
            with col3:
                st.info(f"**Fastest:** {cost_analysis.get('fastest', 'N/A')}")

if __name__ == "__main__":
    main()

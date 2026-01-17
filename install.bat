@echo off
REM Simple one-command installer for Windows

echo ============================================
echo RAG Pipeline Optimizer - Simple Install
echo ============================================
echo.

echo Step 1: Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Step 2: Installing dependencies (this may take 5-10 minutes)...
echo Please be patient...
echo.

pip install fastapi==0.109.0
pip install uvicorn[standard]==0.27.0
pip install streamlit==1.30.0
pip install openai==1.10.0
pip install langchain==0.1.0
pip install langchain-openai==0.0.2
pip install langchain-community==0.0.10
pip install python-dotenv==1.0.0
pip install python-multipart==0.0.6
pip install pydantic==2.5.3
pip install pydantic-settings==2.1.0
pip install pandas==2.1.4
pip install plotly==5.18.0
pip install PyPDF2==3.0.1
pip install python-docx==1.1.0
pip install aiofiles==23.2.1
pip install httpx==0.26.0

echo.
echo Step 3: Installing ML packages (may take longer)...
pip install sentence-transformers==2.2.2
pip install chromadb==0.4.18
pip install faiss-cpu==1.7.4

echo.
echo Step 4: Installing test dependencies...
pip install pytest==7.4.4
pip install pytest-asyncio==0.23.3

echo.
echo ============================================
echo Installation Complete!
echo ============================================
echo.

echo Creating directories...
if not exist "data\uploads" mkdir data\uploads
if not exist "data\vectordb" mkdir data\vectordb

if not exist ".env" (
    echo Creating .env file...
    copy .env.example .env
    echo.
    echo IMPORTANT: Edit .env and add your OPENAI_API_KEY!
)

echo.
echo Next steps:
echo 1. Edit .env file and add your OpenAI API key
echo 2. Run: python verify.py
echo 3. Run: start.bat
echo.
pause

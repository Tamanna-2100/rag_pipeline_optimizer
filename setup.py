#!/usr/bin/env python3
"""
Setup script for RAG Pipeline Optimizer
Handles environment setup, dependency installation, and initial configuration
"""

import os
import sys
import subprocess
from pathlib import Path

def print_step(message):
    print(f"\n{'='*60}")
    print(f"  {message}")
    print(f"{'='*60}\n")

def check_python_version():
    """Ensure Python 3.10+ is installed"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print("❌ Python 3.10 or higher is required")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        sys.exit(1)
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")

def create_directories():
    """Create necessary directories"""
    print_step("Creating directories")
    
    dirs = [
        "data/uploads",
        "data/vectordb",
        "logs"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {dir_path}")

def create_env_file():
    """Create .env file from example if it doesn't exist"""
    print_step("Setting up environment file")
    
    if not os.path.exists(".env"):
        if os.path.exists(".env.example"):
            with open(".env.example", "r") as example, open(".env", "w") as env:
                env.write(example.read())
            print("✅ Created .env file from .env.example")
            print("\n⚠️  IMPORTANT: Edit .env file and add your API keys:")
            print("   - OPENAI_API_KEY")
            print("   - COHERE_API_KEY (optional)")
        else:
            print("❌ .env.example not found")
    else:
        print("✅ .env file already exists")

def install_dependencies():
    """Install Python dependencies"""
    print_step("Installing dependencies")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "--upgrade", "pip"
        ])
        print("✅ Updated pip")
        
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✅ Installed all dependencies")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        sys.exit(1)

def verify_installation():
    """Verify key packages are installed"""
    print_step("Verifying installation")
    
    required_packages = [
        "fastapi",
        "streamlit",
        "langchain",
        "openai"
    ]
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} installed")
        except ImportError:
            print(f"❌ {package} not found")

def display_next_steps():
    """Display next steps for the user"""
    print_step("Setup Complete!")
    
    print("""
Next steps:

1. Configure your API keys in .env file:
   - Add your OPENAI_API_KEY
   - (Optional) Add COHERE_API_KEY

2. Start the backend server:
   uvicorn backend.main:app --reload --port 8000

3. In a new terminal, start the frontend:
   streamlit run frontend/app.py

4. Open your browser to:
   http://localhost:8501

5. (Optional) Run with Docker:
   docker-compose up --build

For more information, see README.md
    """)

def main():
    print("\n🚀 RAG Pipeline Optimizer - Setup\n")
    
    check_python_version()
    create_directories()
    create_env_file()
    
    response = input("\nInstall dependencies? (y/n): ")
    if response.lower() == 'y':
        install_dependencies()
        verify_installation()
    
    display_next_steps()

if __name__ == "__main__":
    main()

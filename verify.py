

import sys
import os
from pathlib import Path

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}{text.center(60)}{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}\n")

def check_mark(passed):
    return f"{Colors.GREEN}✓{Colors.END}" if passed else f"{Colors.RED}✗{Colors.END}"

def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    passed = version.major == 3 and version.minor >= 10
    print(f"  {check_mark(passed)} Python {version.major}.{version.minor}.{version.micro}")
    if not passed:
        print(f"    {Colors.YELLOW}⚠ Python 3.10+ required{Colors.END}")
    return passed

def check_dependencies():
    "Check if required packages are installed"
    print("\nChecking dependencies...")
    
    required = {
        'fastapi': 'FastAPI',
        'streamlit': 'Streamlit',
        'langchain': 'LangChain',
        'openai': 'OpenAI',
        'chromadb': 'ChromaDB',
        'sentence_transformers': 'Sentence Transformers'
    }
    
    results = {}
    for package, name in required.items():
        try:
            __import__(package)
            print(f"  {check_mark(True)} {name}")
            results[package] = True
        except ImportError:
            print(f"  {check_mark(False)} {name} - Not installed")
            results[package] = False
    
    return all(results.values())

def check_env_file():
    """Check .env file exists and has required keys"""
    print("\nChecking environment configuration...")
    
    if not os.path.exists('.env'):
        print(f"  {check_mark(False)} .env file missing")
        print(f"    {Colors.YELLOW}Run: cp .env.example .env{Colors.END}")
        return False
    
    print(f"  {check_mark(True)} .env file exists")
    
    # Check for API key
    with open('.env', 'r') as f:
        content = f.read()
        has_openai = 'OPENAI_API_KEY' in content and 'your_openai_api_key' not in content
        
        if has_openai:
            print(f"  {check_mark(True)} OPENAI_API_KEY configured")
        else:
            print(f"  {check_mark(False)} OPENAI_API_KEY not configured")
            print(f"    {Colors.YELLOW}Add your OpenAI API key to .env{Colors.END}")
            return False
    
    return True

def check_directory_structure():
    """Check required directories exist"""
    print("\nChecking directory structure...")
    
    required_dirs = [
        'backend',
        'backend/pipelines',
        'backend/evaluator',
        'backend/utils',
        'frontend',
        'data/uploads',
        'data/vectordb',
        'tests'
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        exists = os.path.isdir(dir_path)
        if exists:
            print(f"  {check_mark(True)} {dir_path}")
        else:
            print(f"  {check_mark(False)} {dir_path} - Missing")
            all_exist = False
    
    return all_exist

def check_required_files():
    """Check required files exist"""
    print("\nChecking required files...")
    
    required_files = [
        'backend/main.py',
        'backend/config.py',
        'frontend/app.py',
        'requirements.txt',
        'docker-compose.yml',
        'Dockerfile'
    ]
    
    all_exist = True
    for file_path in required_files:
        exists = os.path.isfile(file_path)
        if exists:
            print(f"  {check_mark(True)} {file_path}")
        else:
            print(f"  {check_mark(False)} {file_path} - Missing")
            all_exist = False
    
    return all_exist

def main():
    print_header("RAG Pipeline Optimizer - Verification")
    
    checks = {
        'Python Version': check_python_version(),
        'Dependencies': check_dependencies(),
        'Environment Config': check_env_file(),
        'Directory Structure': check_directory_structure(),
        'Required Files': check_required_files()
    }
    
    print_header("Verification Summary")
    
    for check_name, passed in checks.items():
        status = f"{Colors.GREEN}PASS{Colors.END}" if passed else f"{Colors.RED}FAIL{Colors.END}"
        print(f"  {check_name}: {status}")
    
    print("\n" + "="*60 + "\n")
    
    if all(checks.values()):
        print(f"{Colors.GREEN}✓ All checks passed! Ready to run.{Colors.END}\n")
        print("Next steps:")
        print("  1. Start backend:  uvicorn backend.main:app --reload --port 8000")
        print("  2. Start frontend: streamlit run frontend/app.py")
        print("\nOr use quick start:")
        print("  Windows: start.bat")
        print("  Linux/Mac: ./start.sh")
        return 0
    else:
        print(f"{Colors.YELLOW}⚠ Some checks failed. Please fix the issues above.{Colors.END}\n")
        print("Quick fixes:")
        if not checks['Dependencies']:
            print("  - Run: pip install -r requirements.txt")
        if not checks['Environment Config']:
            print("  - Run: cp .env.example .env")
            print("  - Edit .env and add your OPENAI_API_KEY")
        if not checks['Directory Structure'] or not checks['Required Files']:
            print("  - Run setup script: setup.bat (Windows) or ./setup.sh (Linux/Mac)")
        return 1

if __name__ == "__main__":
    sys.exit(main())

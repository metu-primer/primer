#!/usr/bin/env python3
"""
Setup script for PRIMER Image Search Engine
This script ensures all required dependencies and data are properly installed.
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors gracefully"""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
            return True
        else:
            print(f"❌ {description} failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ {description} failed: {e}")
        return False

def check_python_version():
    """Check if Python version is supported"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} is supported")
    return True

def install_requirements():
    """Install Python requirements"""
    if os.path.exists('requirements.txt'):
        return run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip") and \
               run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing requirements")
    else:
        print("❌ requirements.txt not found")
        return False

def download_nltk_data():
    """Download required NLTK data"""
    commands = [
        f"{sys.executable} -c \"import nltk; nltk.download('punkt', quiet=True); nltk.download('brown', quiet=True)\"",
        f"{sys.executable} -m textblob.download_corpora"
    ]
    
    success = True
    for cmd in commands:
        if not run_command(cmd, "Downloading NLTK/TextBlob data"):
            success = False
            
    return success

def verify_installation():
    """Verify that all components are working"""
    print("🔍 Verifying installation...")
    
    try:
        # Test CLIP import
        import clip
        print("✅ CLIP is available")
        
        # Test FAISS import
        import faiss
        print("✅ FAISS is available")
        
        # Test Flask import
        import flask
        print("✅ Flask is available")
        
        # Test NLTK data
        import nltk
        nltk.data.find('tokenizers/punkt')
        nltk.data.find('corpora/brown')
        print("✅ NLTK data is available")
        
        # Test TextBlob
        from textblob import TextBlob
        TextBlob("test").sentiment
        print("✅ TextBlob is working")
        
        return True
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        return False

def main():
    print("🚀 PRIMER Image Search Engine Setup")
    print("=" * 50)
    
    success = True
    
    # Check Python version
    if not check_python_version():
        success = False
    
    # Install requirements
    if success and not install_requirements():
        success = False
    
    # Download NLTK data
    if success and not download_nltk_data():
        success = False
    
    # Verify installation
    if success and not verify_installation():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 Setup completed successfully!")
        print("\nYou can now run the application:")
        print("  Local: python app.py")
        print("  Docker: docker-compose up --build")
    else:
        print("❌ Setup failed. Please check the errors above and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()

# Copyright © 2025
# Sinan Kalkan, Ahmet Kılavuz, Alperen Ovak, Ali Özçelik, Feyza Yavuz
# This file is part of the Image Search Engine project.
# Licensed under the Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)
# https://creativecommons.org/licenses/by-nc/4.0/

from flask import Flask, request, jsonify
import logging
from system_manager import system_manager
from flask_cors import CORS
from managers.config_manager import ConfigManager
import queue
import threading
import os
from googletrans import Translator

# Check if running in Docker or has GUI support
DOCKER_ENV = os.getenv('DOCKER_ENV', 'false').lower() == 'true'

# Conditional import for tkinter (only when not in Docker)
try:
    if not DOCKER_ENV:
        import tkinter as tk
        from tkinter import filedialog
        TKINTER_AVAILABLE = True
    else:
        TKINTER_AVAILABLE = False
except ImportError:
    TKINTER_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Function to ensure NLTK data is available
def ensure_nltk_data():
    """Download required NLTK data if not already present"""
    try:
        import nltk
        import ssl
        
        # Handle SSL certificate issues on some systems
        try:
            _create_unverified_https_context = ssl._create_unverified_context
        except AttributeError:
            pass
        else:
            ssl._create_default_https_context = _create_unverified_https_context
        
        # Check and download required data
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            logger.info("Downloading NLTK punkt tokenizer...")
            nltk.download('punkt', quiet=True)
        
        try:
            nltk.data.find('corpora/brown')
        except LookupError:
            logger.info("Downloading NLTK brown corpus...")
            nltk.download('brown', quiet=True)
            
        # Download TextBlob corpora if needed
        try:
            from textblob import TextBlob
            # Test if corpora is available
            TextBlob("test").sentiment
        except Exception as e:
            if "missing some required data" in str(e).lower():
                logger.info("Downloading TextBlob corpora...")
                import subprocess
                subprocess.run(['python', '-m', 'textblob.download_corpora'], 
                             capture_output=True, text=True)
                
    except Exception as e:
        logger.warning(f"Could not ensure NLTK data availability: {e}")

# Ensure NLTK data is available on startup
ensure_nltk_data()

# Queues for communicating between Flask and Tkinter
request_queue = queue.Queue()
response_queue = queue.Queue()

app = Flask(__name__)
CORS(app)

# Initialize ConfigManager
config_manager = ConfigManager()

# Initialize Google Translator
translator = Translator()

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    errors = []

    try:

        query = data.get('query')
        selected_index = data.get('selectedIndex')
        url_list = data.get('url')
        k = data.get('k')
        selected_device = data.get('selectedDevice')
        threshold = data.get('threshold')
        language = data.get('language')

        # Log received parameters
        logger.info(f"Query: {query}")
        logger.info(f"Selected Index: {selected_index}")
        logger.info(f"URL List: {url_list}")
        logger.info(f"k: {k}")
        logger.info(f"Selected Device: {selected_device}")
        logger.info(f"Threshold: {threshold}")
        logger.info(f"Language: {language}")

        # Detect language and translate if not English
        try:
            detected_lang = translator.detect(query).lang
            logger.info(f"Detected language: {detected_lang}")
            if detected_lang != 'en':
                translated = translator.translate(query, src=detected_lang, dest='en').text
                logger.info(f"Translated Query: {translated}")
                query = translated
        except Exception as e:
            errors.append(f"Translation failed: {str(e)}")

        # Ensure URL is formatted correctly and handle Docker path conversion
        def clean_path(path):
            return path.replace("\\\\", "\\")

        def convert_path_for_docker(path):
            """Convert local path to Docker container path if running in Docker"""
            print(f"[PATH DEBUG] Original path: {path}")
            print(f"[PATH DEBUG] Docker environment: {DOCKER_ENV}")
            print(f"[PATH DEBUG] Operating system: {os.name}")
            
            if DOCKER_ENV and path:
                import os.path
                import re
                import platform
                
                # Get current operating system
                current_os = platform.system().lower()
                print(f"[PATH DEBUG] Platform system: {current_os}")
                
                # Normalize path separators for cross-platform compatibility
                normalized_path = path.replace('\\', '/')
                print(f"[PATH DEBUG] Normalized path: {normalized_path}")
                
                container_path = None
                
                if current_os == 'darwin':  # macOS
                    if normalized_path.startswith('/Users/'):
                        # Convert /Users/username/... to /app/host_home/...
                        container_path = re.sub(r'^/Users/[^/]+/', '/app/host_home/', normalized_path)
                        print(f"[PATH DEBUG] macOS: Converted {normalized_path} to {container_path}")
                
                elif current_os == 'linux':  # Linux
                    if normalized_path.startswith('/home/'):
                        # Convert /home/username/... to /app/host_home/...
                        container_path = re.sub(r'^/home/[^/]+/', '/app/host_home/', normalized_path)
                        print(f"[PATH DEBUG] Linux: Converted {normalized_path} to {container_path}")
                    elif normalized_path.startswith('/root/'):
                        # Convert /root/... to /app/host_home/...  
                        container_path = normalized_path.replace('/root/', '/app/host_home/')
                        print(f"[PATH DEBUG] Linux (root): Converted {normalized_path} to {container_path}")
                    elif normalized_path.startswith('/'):
                        # For absolute Linux paths, try to map them relative to host_home
                        # This handles cases where the path might be mounted differently
                        print(f"[PATH DEBUG] Linux: Absolute path {normalized_path}, checking if accessible in container")
                        # Try the path as-is first, then check if it exists in container
                        if os.path.exists(normalized_path):
                            container_path = normalized_path
                        elif os.path.exists(f"/app/host_home{normalized_path}"):
                            container_path = f"/app/host_home{normalized_path}"
                
                elif current_os == 'windows':  # Windows
                    # Handle Windows paths like C:\Users\username\... or C:/Users/username/...
                    if re.match(r'^[A-Za-z]:[/\\]Users[/\\]', normalized_path):
                        # Convert C:/Users/username/... to /app/host_home/...
                        container_path = re.sub(r'^[A-Za-z]:[/\\]Users[/\\][^/\\]+[/\\]?', '/app/host_home/', normalized_path)
                        print(f"[PATH DEBUG] Windows: Converted {normalized_path} to {container_path}")
                
                if container_path:
                    logger.info(f"Converted path from {path} to {container_path}")
                    
                    # Validate that the path exists in container
                    if not os.path.exists(container_path):
                        print(f"[PATH DEBUG] Path {container_path} does not exist in container")
                        logger.warning(f"Path {container_path} does not exist in container")
                        # Try to list parent directory for debugging
                        parent_dir = os.path.dirname(container_path)
                        print(f"[PATH DEBUG] Checking parent directory: {parent_dir}")
                        if os.path.exists(parent_dir):
                            try:
                                contents = os.listdir(parent_dir)
                                print(f"[PATH DEBUG] Parent directory contents: {contents[:10]}...")  # Limit output
                            except Exception as e:
                                print(f"[PATH DEBUG] Error listing parent directory: {e}")
                        return path  # Return original path as fallback
                    else:
                        print(f"[PATH DEBUG] Path {container_path} exists in container!")
                    
                    return container_path
                else:
                    print(f"[PATH DEBUG] Path {normalized_path} doesn't match expected user directory patterns")
                    logger.info(f"Path {normalized_path} doesn't match expected patterns, using as-is")
            else:
                print(f"[PATH DEBUG] Not in Docker environment or no path provided")
            return path

        if url_list:
            try:
                cleaned_path = clean_path(url_list[0])
                url_list = convert_path_for_docker(cleaned_path)
                logger.info(f"Final URL path: {url_list}")
                print(f"[PATH DEBUG] Final URL path: {url_list}")
            except Exception as e:
                errors.append(f"URL processing failed: {str(e)}")
        
        # Call the system manager function
        try:
            print("Calling system_manager...")
            images, suggestion = system_manager(query, selected_index, url_list, k, selected_device, threshold)
        except Exception as e:
            errors.append(f"System manager failed: {str(e)}")
            images, suggestion = {}, query  # fallback response


        if detected_lang != 'en' and suggestion != "":
            translated = translator.translate(suggestion, src='en', dest=detected_lang)
            suggestion = translated.text
            logger.info(f"Translated suggestion: {suggestion}")
        

        # Save settings for future requests
        config_manager.set_last_settings(selected_index, query, k, selected_device, threshold, language)

        # Convert images dictionary for response
        image_list = [{"name": name, "data": data} for name, data in images.items()]

        return jsonify({
            "images": image_list,
            "selected_index": selected_index,
            "url": url_list,
            "query": suggestion,
            "k": k,
            "selectedDevice": selected_device,
            "threshold": threshold,
            "warnings": errors 
        }), 200
    
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        return jsonify({"error": "Internal Server Error", "message": str(e)}), 500

@app.route('/settings', methods=['GET'])
def get_settings():
    try:
        """Endpoint to get the last used settings"""
        return jsonify(config_manager.get_last_settings()), 200  # Explicit 200 OK
    except Exception as e:
        logger.error(f"Error retrieving settings: {str(e)}", exc_info=True)
        return jsonify({"error": "Internal Server Error", "message": str(e)}), 500
    
@app.route('/settings', methods=['POST'])
def set_settings():
    """Endpoint to update the last used settings"""
    try:
        # Extract data from the incoming JSON request
        data = request.get_json()

        # Ensure all necessary data is provided
        required_fields = ['selectedIndex', 'url', 'k', 'selectedDevice', 'threshold', 'savedUrls']
        if not all(field in data for field in required_fields):
            return jsonify({"error": "Missing required fields"}), 400  # Bad Request if any field is missing

        # Call set_last_settings with individual arguments
        config_manager.set_last_settings(
            selected_index=data['selectedIndex'],
            url=data['url'],
            k=data['k'],
            selected_device=data['selectedDevice'],
            threshold=data['threshold'],
            language=data['language']
        )

        return jsonify({"message": "Settings updated successfully"}), 200  # Success

    except Exception as e:
        return jsonify({"error": str(e)}), 500  # Internal Server Error


@app.route("/select-folder", methods=["GET", "POST"])
def select_folder():
    """Only used for local development with tkinter"""
    if TKINTER_AVAILABLE and not DOCKER_ENV:
        request_queue.put(True)
        folder_path = response_queue.get()
        return jsonify({"path": folder_path})
    else:
        return jsonify({
            "error": "Folder selection not available in Docker mode. Please provide the folder path directly in your search request."
        }), 400

def flask_loop():
    app.run(
        host="0.0.0.0",
        port=5050,
        debug=False,        # No debug mode in thread
        use_reloader=False  # Disable reloader (avoids signal handler)
    )
if __name__ == "__main__":
    # Print current working directory and environment info
    print(f"Current working directory: {os.getcwd()}")
    print(f"Docker environment: {DOCKER_ENV}")
    print(f"Tkinter available: {TKINTER_AVAILABLE}")
    
    # List contents of current directory for debugging
    print("Contents of current directory:")
    try:
        for item in os.listdir('.'):
            print(f"  - {item}")
    except Exception as e:
        print(f"  Error listing directory: {e}")
    
    # Check if mounted directory exists (for Docker)
    if DOCKER_ENV:
        mount_path = "/app/host_home"
        print(f"Checking mount path: {mount_path}")
        if os.path.exists(mount_path):
            print("Mount path exists. Contents:")
            try:
                for item in os.listdir(mount_path):
                    print(f"  - {item}")
            except Exception as e:
                print(f"  Error listing mount directory: {e}")
        else:
            print("Mount path does not exist!")
    
    if TKINTER_AVAILABLE and not DOCKER_ENV:
        # Local environment with GUI: Start Flask in background thread
        threading.Thread(target=flask_loop, daemon=True).start()

        # Tkinter stays in main thread for file dialogs
        root = tk.Tk()
        root.withdraw()
        while True:
            _ = request_queue.get()
            folder = filedialog.askdirectory()
            response_queue.put(folder if folder else None)
    else:
        # Docker environment or no GUI: Run Flask directly
        print("Running in Docker/headless mode")
        app.run(
            host="0.0.0.0",
            port=5000,  # Use port 5000 as defined in Dockerfile
            debug=False
        )

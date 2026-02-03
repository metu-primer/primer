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
import re
import platform
import inspect, asyncio

def _maybe_await(obj):
    """Return awaited result if obj is awaitable, else return obj as-is."""
    return asyncio.run(obj) if inspect.isawaitable(obj) else obj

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


# ==================== Face Manager (Lazy Loaded) ====================

_face_manager = None

def get_face_manager():
    """Lazy load face manager on first use"""
    global _face_manager
    if _face_manager is None:
        from managers.face_manager import FaceManager
        _face_manager = FaceManager()
    return _face_manager


# ==================== Main Prediction Endpoint ====================

@app.route('/predict', methods=['POST'])
def predict():
    # ---------- helpers ----------
    def _maybe_await(obj):
        """Await if obj is awaitable, else return as-is."""
        return asyncio.run(obj) if inspect.isawaitable(obj) else obj

    def clean_path(path: str) -> str:
        # collapse double backslashes to single (Windows copy/paste)
        return path.replace("\\\\", "\\")

    def is_plausible_path(s: str) -> bool:
        # quick heuristic: looks like a filesystem path (Windows or POSIX)
        if not isinstance(s, str) or not s:
            return False
        return (
            "\\" in s or "/" in s or
            re.match(r"^[A-Za-z]:(/|\\)", s) is not None or
            s.startswith("~/") or s.startswith("~\\") or
            s.startswith("/")
        )

    def convert_path_for_docker(path: str) -> str:
        """Convert host path to container path if we appear to run in Docker and a bind mount exists."""
        try:
            docker_env = bool(os.environ.get("DOCKER_ENV")) or bool(globals().get("DOCKER_ENV", False))
        except Exception:
            docker_env = False

        print(f"[PATH DEBUG] Original path: {path}")
        print(f"[PATH DEBUG] Docker environment: {docker_env}")
        print(f"[PATH DEBUG] Operating system: {os.name}")

        if not path or not docker_env:
            print(f"[PATH DEBUG] Not in Docker environment or no path provided")
            return path

        current_os = platform.system().lower()
        print(f"[PATH DEBUG] Platform system: {current_os}")

        normalized_path = path.replace('\\', '/')
        print(f"[PATH DEBUG] Normalized path: {normalized_path}")

        container_path = None

        if current_os == 'darwin':  # macOS
            if normalized_path.startswith('/Users/'):
                container_path = re.sub(r'^/Users/[^/]+/', '/app/host_home/', normalized_path)
                print(f"[PATH DEBUG] macOS: Converted {normalized_path} to {container_path}")

        elif current_os == 'linux':  # Linux
            if normalized_path.startswith('/home/'):
                container_path = re.sub(r'^/home/[^/]+/', '/app/host_home/', normalized_path)
                print(f"[PATH DEBUG] Linux: Converted {normalized_path} to {container_path}")
            elif normalized_path.startswith('/root/'):
                container_path = normalized_path.replace('/root/', '/app/host_home/')
                print(f"[PATH DEBUG] Linux (root): Converted {normalized_path} to {container_path}")
            elif normalized_path.startswith('/'):
                print(f"[PATH DEBUG] Linux: Absolute path {normalized_path}, checking if accessible in container")
                if os.path.exists(normalized_path):
                    container_path = normalized_path
                elif os.path.exists(f"/app/host_home{normalized_path}"):
                    container_path = f"/app/host_home{normalized_path}"

        elif current_os == 'windows':
            # e.g., C:\Users\name\...
            if re.match(r'^[A-Za-z]:[/\\]Users[/\\]', normalized_path):
                container_path = re.sub(
                    r'^[A-Za-z]:[/\\]Users[/\\][^/\\]+[/\\]?', '/app/host_home/', normalized_path
                )
                print(f"[PATH DEBUG] Windows: Converted {normalized_path} to {container_path}")

        if container_path:
            # validate existence; if missing, fallback to original
            if not os.path.exists(container_path):
                print(f"[PATH DEBUG] Path {container_path} does not exist in container; falling back")
                try:
                    parent_dir = os.path.dirname(container_path)
                    print(f"[PATH DEBUG] Parent dir: {parent_dir}")
                    if os.path.exists(parent_dir):
                        contents = os.listdir(parent_dir)
                        print(f"[PATH DEBUG] Parent contents (first 10): {contents[:10]}")
                except Exception as e:
                    print(f"[PATH DEBUG] Error listing parent: {e}")
                return path
            else:
                print(f"[PATH DEBUG] Path {container_path} exists in container")
            return container_path

        print(f"[PATH DEBUG] No mapping rule matched; using original path")
        return path

    # ---------- function body ----------
    data = request.get_json() or {}
    errors = []

    # defaults
    detected_lang = 'en'
    suggestion = ""

    try:
        # pull inputs
        query = data.get('query')
        selected_index = data.get('selectedIndex')  # keep camelCase for FE
        raw_url = data.get('url')
        k = data.get('k')
        selected_device = data.get('selectedDevice')
        threshold = data.get('threshold')
        language = data.get('language')
        face_filter = data.get('faceFilter')  # NEW: optional face filter

        logger.info(f"Query: {query}")
        logger.info(f"Selected Index: {selected_index}")
        logger.info(f"URL (raw): {raw_url}")
        logger.info(f"k: {k}")
        logger.info(f"Selected Device: {selected_device}")
        logger.info(f"Threshold: {threshold}")
        logger.info(f"Language: {language}")
        logger.info(f"Face Filter: {face_filter}")

        # ---- Language handling (sync-safe). We do NOT call async detect(). ----
        try:
            if isinstance(language, str) and language.strip():
                detected_lang = language.strip().lower()
            else:
                detected_lang = 'en'

            if query and detected_lang != 'en':
                # best-effort translation to English before search
                try:
                    res = translator.translate(query, src=detected_lang, dest='en')
                    res = _maybe_await(res)
                    query = getattr(res, 'text', res if isinstance(res, str) else str(res))
                    logger.info(f"Translated Query to EN: {query}")
                except Exception as te:
                    errors.append(f"Translation skipped: {str(te)}")
        except Exception as e:
            errors.append(f"Language handling failed: {str(e)}")

        # ---- URL normalization: pick the first plausible path string ----
        url_path = None
        try:
            if isinstance(raw_url, list):
                # choose the first entry that looks like a path
                for item in raw_url:
                    if isinstance(item, str) and is_plausible_path(item):
                        url_path = clean_path(item)
                        break
            elif isinstance(raw_url, str):
                if is_plausible_path(raw_url):
                    url_path = clean_path(raw_url)

            if url_path:
                url_path = convert_path_for_docker(url_path)
                logger.info(f"Final URL path (normalized): {url_path}")
                print(f"[PATH DEBUG] Final URL path: {url_path}")
        except Exception as e:
            errors.append(f"URL processing failed: {str(e)}")

        # ---- Call system_manager with optional face filter ----
        try:
            print("Calling system_manager...")
            images, suggestion = system_manager(
                query,
                selected_index,
                url_path,
                k,
                selected_device,
                threshold,
                face_filter  # NEW parameter
            )
        except Exception as e:
            errors.append(f"System manager failed: {str(e)}")
            images, suggestion = {}, (query or "")

        # ---- Translate suggestion back to user's language if needed ----
        try:
            if suggestion and detected_lang != 'en':
                back = translator.translate(suggestion, src='en', dest=detected_lang)
                back = _maybe_await(back)
                suggestion = getattr(back, 'text', back if isinstance(back, str) else str(back))
                logger.info(f"Translated suggestion back to {detected_lang}: {suggestion}")
        except Exception as e:
            errors.append(f"Suggestion translation skipped: {str(e)}")

        # ---- Persist last settings (safe) ----
        try:
            config_manager.set_last_settings(selected_index, query, k, selected_device, threshold, language)
        except Exception as e:
            errors.append(f"Saving settings failed: {str(e)}")

        # ---- Normalize images to list of {name, data} ----
        image_list = []
        try:
            if isinstance(images, dict):
                image_list = [{"name": name, "data": data} for name, data in images.items()]
            elif isinstance(images, list):
                # if already a list of dicts or tuples
                for i, it in enumerate(images):
                    if isinstance(it, dict) and "name" in it and "data" in it:
                        image_list.append(it)
                    elif isinstance(it, (list, tuple)) and len(it) == 2:
                        image_list.append({"name": str(it[0]), "data": it[1]})
                    else:
                        image_list.append({"name": f"image_{i}", "data": it})
        except Exception as e:
            errors.append(f"Image packing failed: {str(e)}")

        return jsonify({
            "images": image_list,
            "selectedIndex": selected_index,   # keep camelCase for FE
            "k": k,
            "resolvedUrl": url_path,
            "url": raw_url,                    # echo original for debugging
            "query": suggestion,
            "selectedDevice": selected_device,
            "threshold": threshold,
            "warnings": errors
        }), 200

    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        return jsonify({"error": "Internal Server Error", "message": str(e)}), 500


# ==================== Settings Endpoints ====================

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
    #print("hey")
    if TKINTER_AVAILABLE and not DOCKER_ENV:
        request_queue.put(True)
        folder_path = response_queue.get()
        return jsonify({"path": folder_path})
    else:
        return jsonify({
            "error": "Folder selection not available in Docker mode. Please provide the folder path directly in your search request."
        }), 400


# ==================== Face Recognition Endpoints ====================

@app.route('/face/known-faces', methods=['GET'])
def get_known_faces():
    """Get list of registered face names"""
    try:
        face_manager = get_face_manager()
        faces = face_manager.get_known_face_names()
        return jsonify({
            "success": True,
            "faces": faces,
            "count": len(faces)
        }), 200
    except Exception as e:
        logger.error(f"Error getting known faces: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/face/register', methods=['POST'])
def register_face():
    """Register a new face from uploaded image"""
    try:
        data = request.get_json() or {}

        name = data.get('name')
        image_base64 = data.get('imageBase64')
        image_path = data.get('imagePath')

        if not name:
            return jsonify({
                "success": False,
                "error": "Name is required"
            }), 400

        face_manager = get_face_manager()

        if image_base64:
            # Decode base64 image
            import base64
            import cv2
            import numpy as np

            # Remove data URL prefix if present
            if ',' in image_base64:
                image_base64 = image_base64.split(',')[1]

            try:
                image_data = base64.b64decode(image_base64)
                nparr = np.frombuffer(image_data, np.uint8)
                image_array = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

                if image_array is None:
                    return jsonify({
                        "success": False,
                        "error": "Could not decode image. Please try a different image format (JPG/PNG)."
                    }), 400

                logger.info(f"Decoded image shape: {image_array.shape}")
            except Exception as decode_error:
                logger.error(f"Image decode error: {decode_error}")
                return jsonify({
                    "success": False,
                    "error": f"Image decode failed: {str(decode_error)}"
                }), 400

            success, message = face_manager.register_face(name, image_array=image_array)
        elif image_path:
            success, message = face_manager.register_face(name, image_path=image_path)
        else:
            return jsonify({
                "success": False,
                "error": "Either imageBase64 or imagePath is required"
            }), 400

        return jsonify({
            "success": success,
            "message": message
        }), 200 if success else 400

    except Exception as e:
        logger.error(f"Error registering face: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/face/delete', methods=['POST'])
def delete_face():
    """Delete a registered face"""
    try:
        data = request.get_json() or {}
        name = data.get('name')

        if not name:
            return jsonify({
                "success": False,
                "error": "Name is required"
            }), 400

        face_manager = get_face_manager()
        success = face_manager.delete_face(name)

        return jsonify({
            "success": success,
            "message": f"Deleted {name}" if success else f"Face '{name}' not found"
        }), 200 if success else 404

    except Exception as e:
        logger.error(f"Error deleting face: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/face/scan', methods=['POST'])
def scan_folder_for_faces():
    """
    Scan a folder for faces and save metadata.

    This is the NEW metadata-based approach:
    - Scans all images in the folder
    - Identifies which registered faces appear in which images
    - Saves results to .face_metadata.json in the folder
    - Does NOT copy images anywhere

    Request body:
    {
        "folder": "/path/to/images",
        "targetFaces": ["person1", "person2"],  // optional, defaults to all known faces
        "threshold": 0.4  // optional
    }
    """
    try:
        data = request.get_json() or {}

        folder = data.get('folder')
        target_faces = data.get('targetFaces')
        threshold = data.get('threshold')

        if not folder:
            return jsonify({
                "success": False,
                "error": "folder is required"
            }), 400

        if not os.path.exists(folder):
            return jsonify({
                "success": False,
                "error": f"Folder does not exist: {folder}"
            }), 400

        face_manager = get_face_manager()

        # If no target faces specified, use all known faces
        if not target_faces:
            target_faces = face_manager.get_known_face_names()

        if not target_faces:
            return jsonify({
                "success": False,
                "error": "No faces to search for. Register faces first or specify targetFaces."
            }), 400

        logger.info(f"Scanning folder for faces: {folder}, targets: {target_faces}")

        results = face_manager.scan_folder(
            folder_path=folder,
            target_faces=target_faces,
            threshold=threshold
        )

        return jsonify({
            "success": results["success"],
            "scanned": results["scanned"],
            "matched": results["matched"],
            "breakdown": results["breakdown"],
            "metadataPath": results.get("metadata_path", ""),
            "errors": results.get("errors", [])
        }), 200

    except Exception as e:
        logger.error(f"Error scanning folder: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/face/metadata', methods=['GET'])
def get_folder_metadata():
    """
    Get face metadata for a folder.

    Query params:
    - folder: Path to the folder
    """
    try:
        folder = request.args.get('folder')

        if not folder:
            return jsonify({
                "success": False,
                "error": "folder query parameter is required"
            }), 400

        face_manager = get_face_manager()

        if not face_manager.has_metadata(folder):
            return jsonify({
                "success": True,
                "hasMetadata": False,
                "faces": [],
                "message": "No face metadata found. Run /face/scan first."
            }), 200

        # Get available faces in the folder
        available_faces = face_manager.get_available_faces_in_folder(folder)

        return jsonify({
            "success": True,
            "hasMetadata": True,
            "faces": available_faces,
            "count": len(available_faces)
        }), 200

    except Exception as e:
        logger.error(f"Error getting metadata: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ==================== End Face Recognition Endpoints ====================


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

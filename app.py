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
import tkinter as tk
from tkinter import filedialog
from googletrans import Translator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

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

        # Ensure URL is formatted correctly
        def clean_path(path):
            return path.replace("\\\\", "\\")

        if url_list:
            try:
                url_list = clean_path(url_list[0])
            except Exception as e:
                errors.append(f"URL cleaning failed: {str(e)}")
        
        # Call the system manager function
        try:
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


@app.route("/select-folder", methods=["GET"])
def select_folder():
    request_queue.put(True)
    folder_path = response_queue.get()
    return jsonify({"path": folder_path})

def flask_loop():
    app.run(
        host="0.0.0.0",
        port=5050,
        debug=False,        # No debug mode in thread
        use_reloader=False  # Disable reloader (avoids signal handler)
    )
if __name__ == "__main__":
    # Start Flask in background
    threading.Thread(target=flask_loop, daemon=True).start()

    # Tkinter stays in main thread
    root = tk.Tk()
    root.withdraw()
    while True:
        _ = request_queue.get()

        # Create a temporary top-level window to act as parent
        root.attributes('-topmost', True)
        root.update() 
        
        folder = filedialog.askdirectory()

        root.attributes('-topmost', False)

        response_queue.put(folder if folder else None)

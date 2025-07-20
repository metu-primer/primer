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

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize ConfigManager
config_manager = ConfigManager()

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()

    query = data.get('query')
    selected_index = data.get('selectedIndex')
    url_list = data.get('url')
    k = data.get('k')
    selected_device = data.get('selectedDevice')
    threshold = data.get('threshold')

    # Log received parameters
    logger.info(f"Query: {query}")
    logger.info(f"Selected Index: {selected_index}")
    logger.info(f"URL List: {url_list}")
    logger.info(f"k: {k}")
    logger.info(f"Selected Device: {selected_device}")
    logger.info(f"Threshold: {threshold}")

    # Ensure URL is formatted correctly
    def clean_path(path):
        return path.replace("\\\\", "\\")

    if url_list:
        url_list = clean_path(url_list[0])

    # Call the system manager function
    images, suggestion = system_manager(query, selected_index, url_list, k, selected_device, threshold)

    # Save settings for future requests
    config_manager.set_last_settings(query, selected_index, k, selected_device, threshold)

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
    })

@app.route('/settings', methods=['GET'])
def get_settings():
    """Endpoint to get the last used settings"""
    return jsonify(config_manager.get_last_settings()), 200  # Explicit 200 OK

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
            threshold=data['threshold']
        )

        return jsonify({"message": "Settings updated successfully"}), 200  # Success

    except Exception as e:
        return jsonify({"error": str(e)}), 500  # Internal Server Error

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5050, debug=True)

# Copyright © 2025
# Sinan Kalkan, Ahmet Kılavuz, Alperen Ovak, Ali Özçelik, Feyza Yavuz
# This file is part of the Image Search Engine project.
# Licensed under the Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)
# https://creativecommons.org/licenses/by-nc/4.0/

import os
import numpy as np
from managers.config_manager import ConfigManager
from managers.photo_manager import PhotoManager
from managers.query_manager_2 import QueryManager

from PIL import Image
import base64
from io import BytesIO
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
def system_manager(query_text, faiss_model, working_folder, k , selected_device="cuda", threshold=0):
    
    # Step 1: Initialize ConfigManager and update settings.json
    config_manager = ConfigManager()
    config_manager.set_image_path(working_folder)
    
    try:
        config_manager.set_faiss_model(faiss_model)
    except ValueError:
        raise ValueError("Invalid FAISS model.")
    
    # Step 2: Update embeddings for the images in the directory
    photo_manager = PhotoManager()
    print("Updating embeddings...")
    photo_manager.update_embeddings(working_folder)
    
    # Step 3: Get the image embeddings as a numpy array
    print("Fetching image embeddings...")
    image_embeddings, paths = photo_manager.get_embeddings(working_folder)
    
    if image_embeddings.size == 0:
        raise ValueError("No embeddings found.")
    
    # Step 4: Initialize QueryManager with the selected FAISS model and embeddings
    query_manager = QueryManager(faiss_version=faiss_model, image_embeddings=image_embeddings, selected_device = selected_device, threshold=threshold, n_list=100, m=8, n_bits=8)

    
    # Step 5: Find similar images
    print("Finding similar images...")
    distances, indexes, suggestion = query_manager.find_similars(query_text, k, threshold)

    # Change the file extension from .npy to .jpg
    # === NEW: build a map from basename → actual image filename ===
    EXTS = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff']
    image_map = {
        os.path.splitext(fn)[0]: fn
        for fn in os.listdir(working_folder)
        if os.path.splitext(fn)[1].lower() in EXTS
    }
    # For each embedding filename, look up the actual image file
    img_files = []
    for emb in paths:
        base = os.path.splitext(emb)[0]
        img_files.append(image_map.get(base))

    # Step 6: Load and return the images using the correct extensions
    result_images = {}
    for index in indexes[0]:
        image_path = img_files[index]
        if image_path is None:
            logger.warning(f"No image file found for embedding '{paths[index]}'")
            continue

        full_path = os.path.join(working_folder, image_path)
        print(full_path)
    
        image = Image.open(full_path)  # Load image using PIL
    
        # Convert RGBA to RGB if necessary
        if image.mode == 'RGBA':
            image = image.convert('RGB')
    
        # Convert the image to base64
        buffered = BytesIO()
        image.save(buffered, format="JPEG")  # Save image to BytesIO buffer
        # image.save(buffered, format=format.upper())
        img_str = base64.b64encode(buffered.getvalue()).decode('utf-8')  # Encode to base64
        
        # Add to dictionary
        result_images[os.path.basename(image_path)] = img_str
    
    # Remove duplicates
    result_images = {name: img for name, img in result_images.items() if list(result_images.values()).count(img) == 1}
    return result_images, suggestion

# Example usage:
# query_text = "a query text"
# faiss_model = "IndexFlatL2"
# working_folder = "/home/username/images"
# k = 5
# result_images = system_manager(query_text, faiss_model, working_folder, k)
# for img in result_images:
#     img.show()  # To display the images

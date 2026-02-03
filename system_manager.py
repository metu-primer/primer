# Copyright © 2025
# Sinan Kalkan, Ahmet Kılavuz, Alperen Ovak, Ali Özçelik, Feyza Yavuz
# This file is part of the Image Search Engine project.
# Licensed under the Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)
# https://creativecommons.org/licenses/by-nc/4.0/

import os
import numpy as np
from managers.config_manager import ConfigManager
from managers.photo_manager import PhotoManager
from managers.query_manager import QueryManager

from PIL import Image
import base64
from io import BytesIO
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# Lazy-loaded face manager for face filtering
_face_manager = None

def get_face_manager():
    """Lazy load face manager on first use."""
    global _face_manager
    if _face_manager is None:
        from managers.face_manager import FaceManager
        _face_manager = FaceManager()
    return _face_manager


def system_manager(query_text, faiss_model, working_folder, k, selected_device="cuda", threshold=0, face_filter=None):
    """
    Main image search function.

    Args:
        query_text: Text query for CLIP-based search
        faiss_model: FAISS index type (IndexFlatL2, IndexIVFFlat, IndexIVFPQ)
        working_folder: Folder containing images to search
        k: Number of results to return
        selected_device: 'cuda' or 'cpu'
        threshold: Similarity threshold
        face_filter: Optional list of face names to filter by. If provided, only
                    images containing these faces will be searched.

    Returns:
        Tuple of (result_images dict, suggestion string)
    """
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

    # Step 3.5: Apply face filter if specified
    # This filters the embeddings to only include images with the specified faces
    if face_filter and len(face_filter) > 0:
        print(f"Applying face filter for: {face_filter}")
        face_manager = get_face_manager()

        # Get images that contain the specified faces
        matching_images = face_manager.get_images_with_faces(working_folder, face_filter)

        if not matching_images:
            logger.warning("No images found matching the face filter")
            return {}, query_text

        # Filter embeddings and paths to only include matching images
        # Convert matching_images (relative paths) to basenames for comparison
        matching_basenames = set()
        for img_path in matching_images:
            # Get just the filename without extension to match with .npy files
            basename = os.path.splitext(os.path.basename(img_path))[0]
            matching_basenames.add(basename)

        # Filter paths and embeddings
        filtered_indices = []
        for i, emb_path in enumerate(paths):
            emb_basename = os.path.splitext(os.path.basename(emb_path))[0]
            if emb_basename in matching_basenames:
                filtered_indices.append(i)

        if not filtered_indices:
            logger.warning("No embeddings found for face-filtered images")
            return {}, query_text

        # Apply filter
        filtered_embeddings = image_embeddings[filtered_indices]
        filtered_paths = [paths[i] for i in filtered_indices]

        print(f"Face filter: {len(paths)} images -> {len(filtered_paths)} images")

        # Use filtered data for the rest of the search
        image_embeddings = filtered_embeddings
        paths = filtered_paths

    # Step 4: Initialize QueryManager with the selected FAISS model and embeddings
    query_manager = QueryManager(
        faiss_version=faiss_model,
        image_embeddings=image_embeddings,
        selected_device=selected_device,
        threshold=threshold,
        n_list=100, m=8, n_bits=8
    )

    # Step 5: Find similar images
    print("Finding similar images...")
    distances, indexes, suggestion = query_manager.find_similars(query_text, k, threshold)

    # Build a map from basename → actual image filename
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

        image = Image.open(full_path)

        # Convert RGBA to RGB if necessary
        if image.mode == 'RGBA':
            image = image.convert('RGB')

        # Convert the image to base64
        buffered = BytesIO()
        image.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode('utf-8')

        # Add to dictionary
        result_images[os.path.basename(image_path)] = img_str

    # Remove duplicates
    result_images = {name: img for name, img in result_images.items() if list(result_images.values()).count(img) == 1}
    return result_images, suggestion

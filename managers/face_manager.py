# Copyright © 2025
# Sinan Kalkan, Ahmet Kılavuz, Alperen Ovak, Ali Özçelik, Feyza Yavuz
# This file is part of the Image Search Engine project.
# Licensed under the Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)
# https://creativecommons.org/licenses/by-nc/4.0/

import numpy as np
import torch
import cv2
import pickle
import json
import os
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Set
import logging

logger = logging.getLogger(__name__)

# Try to import InsightFace (preferred) or fall back to DeepFace
try:
    from insightface.app import FaceAnalysis
    INSIGHTFACE_AVAILABLE = True
except ImportError:
    INSIGHTFACE_AVAILABLE = False
    logger.warning("InsightFace not available, trying DeepFace...")

try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
except ImportError:
    DEEPFACE_AVAILABLE = False
    logger.warning("DeepFace not available")


class FaceManager:

    METADATA_FILENAME = ".face_metadata.json"
    FACES_DB_FILENAME = "known_faces.pkl"
    IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}

    def __init__(self, faces_db_path: str = None, recognition_threshold: float = 0.4):

        if faces_db_path is None:
            faces_db_path = os.path.join(".", "config", self.FACES_DB_FILENAME)

        self.faces_db_path = faces_db_path
        self.recognition_threshold = recognition_threshold
        self.known_faces: Dict[str, List[np.ndarray]] = {}

        # Initialize face detection/recognition backend
        self.init_backend()

        # Load existing known faces
        self.load_faces()

    def init_backend(self):
        """Initialize the face recognition backend (InsightFace or DeepFace)."""
        self.backend = None

        if INSIGHTFACE_AVAILABLE:
            try:
                ctx_id = 0 if torch.cuda.is_available() else -1
                providers = ['CUDAExecutionProvider', 'CPUExecutionProvider'] if torch.cuda.is_available() else ['CPUExecutionProvider']

                self.app = FaceAnalysis(name='buffalo_l', providers=providers)
                self.app.prepare(ctx_id=ctx_id, det_size=(640, 640), det_thresh=0.5)
                self.backend = 'insightface'
                logger.info(f"Face Recognition: Using InsightFace with {'GPU' if ctx_id >= 0 else 'CPU'}")
                return
            except Exception as e:
                logger.warning(f"Failed to initialize InsightFace: {e}")

        if DEEPFACE_AVAILABLE:
            self.backend = 'deepface'
            self.model_name = "ArcFace"
            self.detector_backend = "retinaface"
            logger.info("Face Recognition: Using DeepFace with ArcFace")
            return

        raise RuntimeError("No face recognition backend available. Install insightface or deepface.")

    # ==================== Known Faces Management ====================

    def save_faces(self, filepath: str = None) -> bool:
        """Save the known faces database to a file."""
        if filepath is None:
            filepath = self.faces_db_path

        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, 'wb') as f:
                pickle.dump(self.known_faces, f)
            logger.info(f"Saved {len(self.known_faces)} known faces to {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error saving faces database: {e}")
            return False

    def load_faces(self, filepath: str = None) -> bool:
        """Load the known faces database from a file."""
        if filepath is None:
            filepath = self.faces_db_path

        if not os.path.exists(filepath):
            logger.info(f"No existing faces database found at {filepath}")
            return False

        try:
            with open(filepath, 'rb') as f:
                self.known_faces = pickle.load(f)
            total_samples = sum(len(embeddings) for embeddings in self.known_faces.values())
            logger.info(f"Loaded {len(self.known_faces)} faces ({total_samples} total samples) from {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error loading faces database: {e}")
            self.known_faces = {}
            return False

    def get_known_face_names(self) -> List[str]:
        """Get list of all registered face names."""
        return list(self.known_faces.keys())

    def delete_face(self, name: str) -> bool:
        """Delete a registered face."""
        if name in self.known_faces:
            del self.known_faces[name]
            self.save_faces()
            return True
        return False

    def register_face(self, name: str, image_path: str = None, image_array: np.ndarray = None, auto_save: bool = True) -> Tuple[bool, str]:

        if image_path is None and image_array is None:
            return False, "Either image_path or image_array must be provided"

        try:
            if image_array is None:
                image_array = cv2.imread(image_path)
                if image_array is None:
                    return False, f"Could not load image from {image_path}"

            # Get face embedding
            faces = self.detect_faces(image_array)

            if len(faces) == 0:
                return False, f"No face detected in the image for {name}"

            if len(faces) > 1:
                logger.info(f"Multiple faces detected, using the largest one for {name}")
                # Select largest face by area
                faces = sorted(faces, key=lambda x: self.get_face_area(x), reverse=True)

            embedding = self.get_embedding(faces[0])

            if name not in self.known_faces:
                self.known_faces[name] = []

            self.known_faces[name].append(embedding)
            logger.info(f"Registered {name} (total samples: {len(self.known_faces[name])})")

            if auto_save:
                self.save_faces()

            return True, f"Successfully registered {name} (sample #{len(self.known_faces[name])})"

        except Exception as e:
            logger.error(f"Error registering face: {e}")
            return False, str(e)

    # ==================== Face Detection & Recognition ====================

    def detect_faces(self, image: np.ndarray) -> List:
        """Detect faces in an image."""
        if self.backend == 'insightface':
            return self.app.get(image)
        else:
            # DeepFace
            try:
                faces = DeepFace.extract_faces(
                    img_path=image,
                    detector_backend=self.detector_backend,
                    enforce_detection=False,
                    align=True
                )
                return faces
            except Exception as e:
                logger.warning(f"Face detection failed: {e}")
                return []

    def get_embedding(self, face) -> np.ndarray:
        """Extract embedding from a detected face."""
        if self.backend == 'insightface':
            return face.embedding
        else:
            # DeepFace - face is a dict with 'face' key containing normalized image
            face_img = face['face'] * 255
            embedding_result = DeepFace.represent(
                img_path=face_img,
                model_name=self.model_name,
                detector_backend="skip",
                enforce_detection=False
            )
            return np.array(embedding_result[0]['embedding'])

    def get_face_area(self, face) -> float:
        """Get the area of a detected face for size comparison."""
        if self.backend == 'insightface':
            bbox = face.bbox
            return (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])
        else:
            # DeepFace
            fa = face['facial_area']
            return fa['w'] * fa['h']

    def cosine_distance(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """Calculate cosine distance between two embeddings."""
        emb1 = emb1 / np.linalg.norm(emb1)
        emb2 = emb2 / np.linalg.norm(emb2)
        return 1 - np.dot(emb1, emb2)

    def identify_face(self, embedding: np.ndarray) -> Tuple[Optional[str], float]:

        best_match = None
        best_distance = float('inf')

        for name, embeddings in self.known_faces.items():
            for known_emb in embeddings:
                distance = self.cosine_distance(embedding, known_emb)
                if distance < best_distance:
                    best_distance = distance
                    best_match = name

        if best_distance < self.recognition_threshold:
            confidence = 1 - best_distance
            return best_match, confidence

        return None, 0.0

    def recognize_faces_in_image(self, image: np.ndarray) -> List[Dict]:

        faces = self.detect_faces(image)
        results = []

        for face in faces:
            embedding = self.get_embedding(face)
            name, confidence = self.identify_face(embedding)

            if name is not None:
                if self.backend == 'insightface':
                    bbox = face.bbox.astype(int).tolist()
                else:
                    fa = face['facial_area']
                    bbox = [fa['x'], fa['y'], fa['x'] + fa['w'], fa['y'] + fa['h']]

                results.append({
                    'name': name,
                    'confidence': float(confidence),
                    'bbox': bbox
                })

        return results

    # ==================== Metadata-Based Scanning ====================

    def scan_folder(self, folder_path: str, target_faces: List[str] = None,
                    threshold: float = None, recursive: bool = True) -> Dict:
        """
        This method scans all images in a folder, identifies faces, and saves
        a metadata file (.face_metadata.json) containing which people appear
        in which images.
        Returns Dict with scan results including counts and any errors
        """
        if threshold is not None:
            original_threshold = self.recognition_threshold
            self.recognition_threshold = threshold

        if target_faces is None:
            target_faces = self.get_known_face_names()

        if not target_faces:
            return {
                "success": False,
                "error": "No faces to search for. Register faces first.",
                "scanned": 0,
                "matched": 0
            }

        target_faces_set = set(target_faces)

        # Collect all image files
        image_files = []
        folder_path = os.path.abspath(folder_path)

        if recursive:
            for root, _, files in os.walk(folder_path):
                for file in files:
                    if Path(file).suffix.lower() in self.IMAGE_EXTENSIONS:
                        image_files.append(os.path.join(root, file))
        else:
            for file in os.listdir(folder_path):
                if Path(file).suffix.lower() in self.IMAGE_EXTENSIONS:
                    image_files.append(os.path.join(folder_path, file))

        # Metadata structure: { "relative/path/to/image.jpg": ["person1", "person2"], ... }
        metadata: Dict[str, List[str]] = {}
        errors = []
        matched_count = 0
        breakdown: Dict[str, int] = {name: 0 for name in target_faces}

        logger.info(f"Scanning {len(image_files)} images for faces: {target_faces}")

        for img_path in image_files:
            try:
                image = cv2.imread(img_path)
                if image is None:
                    errors.append(f"Could not read: {img_path}")
                    continue

                recognized = self.recognize_faces_in_image(image)

                # Filter to only target faces
                found_names = [r['name'] for r in recognized if r['name'] in target_faces_set]
                found_names = list(set(found_names))  # Remove duplicates

                if found_names:
                    # Store relative path for portability
                    rel_path = os.path.relpath(img_path, folder_path)
                    metadata[rel_path] = found_names
                    matched_count += 1

                    for name in found_names:
                        breakdown[name] = breakdown.get(name, 0) + 1

            except Exception as e:
                errors.append(f"Error processing {img_path}: {str(e)}")

        # Save metadata
        metadata_path = os.path.join(folder_path, self.METADATA_FILENAME)
        try:
            with open(metadata_path, 'w') as f:
                json.dump({
                    "version": 1,
                    "target_faces": target_faces,
                    "threshold": self.recognition_threshold,
                    "images": metadata
                }, f, indent=2)
            logger.info(f"Saved face metadata to {metadata_path}")
        except Exception as e:
            errors.append(f"Failed to save metadata: {str(e)}")

        # Restore threshold if changed
        if threshold is not None:
            self.recognition_threshold = original_threshold

        return {
            "success": True,
            "scanned": len(image_files),
            "matched": matched_count,
            "breakdown": breakdown,
            "metadata_path": metadata_path,
            "errors": errors[:10]  # Limit errors returned
        }

    def load_metadata(self, folder_path: str) -> Optional[Dict]:

        metadata_path = os.path.join(folder_path, self.METADATA_FILENAME)

        if not os.path.exists(metadata_path):
            return None

        try:
            with open(metadata_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading metadata: {e}")
            return None

    def get_images_with_faces(self, folder_path: str, face_names: List[str],
                              match_all: bool = False) -> Set[str]:

        metadata = self.load_metadata(folder_path)

        if metadata is None:
            logger.warning(f"No face metadata found in {folder_path}. Run scan_folder first.")
            return set()

        face_names_set = set(face_names)
        matching_images = set()

        for img_path, img_faces in metadata.get("images", {}).items():
            img_faces_set = set(img_faces)

            if match_all:
                # Image must contain all requested faces
                if face_names_set.issubset(img_faces_set):
                    matching_images.add(img_path)
            else:
                # Image must contain at least one requested face
                if face_names_set.intersection(img_faces_set):
                    matching_images.add(img_path)

        return matching_images

    def get_available_faces_in_folder(self, folder_path: str) -> List[str]:

        metadata = self.load_metadata(folder_path)

        if metadata is None:
            return []

        # Collect all unique face names from the metadata
        all_faces = set()
        for faces in metadata.get("images", {}).values():
            all_faces.update(faces)

        return sorted(list(all_faces))

    def has_metadata(self, folder_path: str) -> bool:
        """Check if a folder has face metadata."""
        metadata_path = os.path.join(folder_path, self.METADATA_FILENAME)
        return os.path.exists(metadata_path)

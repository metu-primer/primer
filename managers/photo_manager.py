# Copyright © 2025
# Sinan Kalkan, Ahmet Kılavuz, Alperen Ovak, Ali Özçelik, Feyza Yavuz
# This file is part of the Image Search Engine project.
# Licensed under the Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)
# https://creativecommons.org/licenses/by-nc/4.0/

import clip
import torch
import numpy as np
from PIL import Image
import os
from tqdm import tqdm

class PhotoManager:
    def __init__(self):
        # Load the model and preprocess once during initialization
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)


    # one can use update_embeddings to update the embeddings of the images in the directory
    # and get_embeddings to get the embeddings of the images in the directory

    def update_embeddings(self, directory_path):
        # Traverse all subdirectories
        image_files = []
        for root, _, files in os.walk(directory_path):
            for file in files:
                if file.lower().endswith(('png', 'jpg', 'jpeg', 'bmp', 'gif', 'tiff')):
                    full_path = os.path.join(root, file)
                    relative_path = os.path.relpath(full_path, directory_path)
                    image_files.append((full_path, relative_path))

        embedding_files = []
        for root, _, files in os.walk(directory_path):
            for file in files:
                if file.endswith(".npy"):
                    full_path = os.path.join(root, file)
                    relative_path = os.path.relpath(full_path, directory_path)
                    embedding_files.append(relative_path)

        image_set = set(os.path.splitext(path)[0] for _, path in image_files)
        embedding_set = set(os.path.splitext(path)[0] for path in embedding_files)

        new_images = image_set - embedding_set
        deleted_images = embedding_set - image_set

        print("New images:", new_images, " # of new images:", len(new_images))

        for full_path, rel_path in tqdm(image_files, desc="Creating embeddings for new images"):
            base_name = os.path.splitext(rel_path)[0]
            if base_name in new_images:
                print("Processing image:", full_path)
                embedding = self.get_image_embedding(full_path)

                embedding_path = os.path.join(directory_path, base_name + ".npy")
                os.makedirs(os.path.dirname(embedding_path), exist_ok=True)
                np.save(embedding_path, embedding)

        for deleted in tqdm(deleted_images, desc="Removing embeddings for deleted images"):
            embedding_path = os.path.join(directory_path, deleted + ".npy")
            if os.path.exists(embedding_path):
                os.remove(embedding_path)

        print("Embeddings updated successfully.")

        
    # Not neccesarry since we are using update_embeddings
    def create_embeddings(self, directory_path):
        for root, _, files in os.walk(directory_path):
            for file in files:
                if file.lower().endswith(('png', 'jpg', 'jpeg', 'bmp', 'gif', 'tiff')):
                    image_path = os.path.join(root, file)
                    rel_path = os.path.relpath(image_path, directory_path)
                    base_name = os.path.splitext(rel_path)[0]
                    
                    print("Processing image:", image_path)
                    embedding = self.get_image_embedding(image_path)
                    embedding_path = os.path.join(directory_path, base_name + ".npy")
                    os.makedirs(os.path.dirname(embedding_path), exist_ok=True)
                    np.save(embedding_path, embedding)

        print("Embeddings created and saved successfully.")

    def get_embeddings(self, directory_path):
        embedding_files = []
        for root, _, files in os.walk(directory_path):
            for file in files:
                if file.endswith(".npy"):
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, directory_path)
                    embedding_files.append((full_path, rel_path))

        embeddings = []
        rel_names = []

        for full_path, rel_path in embedding_files:
            embedding = np.load(full_path)
            embeddings.append(embedding)
            rel_names.append(rel_path)

        return np.concatenate(embeddings, axis=0) if embeddings else np.array([]), rel_names # Return concatenated embeddings or empty array
    

    def get_image_embedding(self, image_path):
        print("get_image_embed:", image_path)
        image = self.preprocess(Image.open(image_path)).unsqueeze(0).to(self.device)
        with torch.no_grad():
            image_features = self.model.encode_image(image)
        return image_features.cpu().numpy()

    
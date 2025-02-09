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
        # List all image files in the directory (including png, jpg, jpeg, etc.)
        image_files = [f for f in os.listdir(directory_path) if
                       os.path.isfile(os.path.join(directory_path, f)) and f.lower().endswith(('png', 'jpg', 'jpeg', 'bmp', 'gif', 'tiff'))]

        # List all existing embedding files
        embedding_files = [f for f in os.listdir(directory_path) if f.endswith(".npy")]

        # Create a set of image file names without extensions
        image_set = set(os.path.splitext(image_file)[0] for image_file in image_files)

        # Create a set of embedding file names without extensions
        embedding_set = set(os.path.splitext(embedding_file)[0] for embedding_file in embedding_files)

        # Find new images that need embeddings
        new_images = image_set - embedding_set
        # Find deleted images whose embeddings should be removed
        deleted_images = embedding_set - image_set

        print(directory_path)
        print("New images:", new_images, " # of new images:", len(new_images))

        # Create embeddings for new images
        for image_file in tqdm(new_images, desc="Creating embeddings for new images"):
            # Dynamically choose the correct image file extension
            image_path = next((os.path.join(directory_path, image_file + ext) for ext in ['.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff']
                               if os.path.exists(os.path.join(directory_path, image_file + ext))), None)

            if image_path:
                print("Processing image:", image_path)
                embedding = self.get_image_embedding(image_path)
                embedding_file = image_file + ".npy"
                embedding_path = os.path.join(directory_path, embedding_file)
                np.save(embedding_path, embedding)
            else:
                print(f"Warning: No valid image found for {image_file}")

        # Remove embeddings for deleted images
        for deleted_image in tqdm(deleted_images, desc="Removing embeddings for deleted images"):
            embedding_path = os.path.join(directory_path, deleted_image + ".npy")
            if os.path.exists(embedding_path):
                os.remove(embedding_path)

        print("Embeddings updated successfully.")
        
    # Not neccesarry since we are using update_embeddings
    def create_embeddings(self,directory_path):
        image_files = [f for f in os.listdir(directory_path) if os.path.isfile(os.path.join(directory_path, f))]

        for image_file in tqdm(image_files):
            image_path = os.path.join(directory_path, image_file)
            embedding = self.get_image_embedding(image_path)
            embedding_file = os.path.splitext(image_file)[0] + ".npy"
            embedding_path = os.path.join(directory_path, embedding_file)
            np.save(embedding_path, embedding)

        print("Embeddings created and saved successfully.")

    def get_embeddings(self, directory_path):
        embedding_files = [f for f in os.listdir(directory_path) if f.endswith(".npy")]
        embeddings = []

        for embedding_file in embedding_files:
            embedding_path = os.path.join(directory_path, embedding_file)
            embedding = np.load(embedding_path)
            embeddings.append(embedding)

        return np.concatenate(embeddings, axis=0) if embeddings else np.array([]), embedding_files # Return concatenated embeddings or empty array
    

    def get_image_embedding(self, image_path):
        print("get_image_embed:", image_path)
        image = self.preprocess(Image.open(image_path)).unsqueeze(0).to(self.device)
        with torch.no_grad():
            image_features = self.model.encode_image(image)
        return image_features.cpu().numpy()

    
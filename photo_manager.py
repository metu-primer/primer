import clip
import torch
import numpy as np
from PIL import Image
import os
from tqdm import tqdm

# Load the model
device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)

class PhotoManager:

    def get_image_embedding(self,image_path):
        image = preprocess(Image.open(image_path)).unsqueeze(0).to(device)
        with torch.no_grad():
            image_features = model.encode_image(image)
        return image_features.cpu().numpy()


    """def create_embeddings(directory_path, output_path):
        embeddings = []
        image_files = [f for f in os.listdir(directory_path) if os.path.isfile(os.path.join(directory_path, f))]
    
        for image_file in tqdm(image_files):
            image_path = os.path.join(directory_path, image_file)
            embedding = get_image_embedding(image_path)
            embeddings.append(embedding)
    
        embeddings_array = np.concatenate(embeddings, axis=0)
        np.save(output_path, embeddings_array)
        print(f"Saved embeddings to {output_path}")"""


    def create_embeddings(self,directory_path):
        image_files = [f for f in os.listdir(directory_path) if os.path.isfile(os.path.join(directory_path, f))]

        for image_file in tqdm(image_files):
            image_path = os.path.join(directory_path, image_file)
            embedding = self.get_image_embedding(image_path)
            embedding_file = os.path.splitext(image_file)[0] + ".npy"
            embedding_path = os.path.join(directory_path, embedding_file)
            np.save(embedding_path, embedding)

        print("Embeddings created and saved successfully.")


    def update_embeddings(self, directory_path):
        # List all image files in the directory
        image_files = [f for f in os.listdir(directory_path) if
                       os.path.isfile(os.path.join(directory_path, f)) and f.lower().endswith(('png', 'jpg', 'jpeg'))]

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

        # Create embeddings for new images
        for image_file in tqdm(new_images, desc="Creating embeddings for new images"):
            image_path = os.path.join(directory_path,
                                      image_file + ".jpg")  # You might need to handle different image formats
            embedding = self.get_image_embedding(image_path)
            embedding_file = image_file + ".npy"
            embedding_path = os.path.join(directory_path, embedding_file)
            np.save(embedding_path, embedding)

        # Remove embeddings for deleted images
        for deleted_image in tqdm(deleted_images, desc="Removing embeddings for deleted images"):
            embedding_path = os.path.join(directory_path, deleted_image + ".npy")
            if os.path.exists(embedding_path):
                os.remove(embedding_path)

        print("Embeddings updated successfully.")


    def get_embeddings(self,directory_path):
        embedding_files = [f for f in os.listdir(directory_path) if f.endswith(".npy")]
        embeddings = []

        for embedding_file in embedding_files:
            embedding_path = os.path.join(directory_path, embedding_file)
            embedding = np.load(embedding_path)
            embeddings.append(embedding)

        return embeddings



from managers.photo_manager import PhotoManager
import os
import numpy as np


# Assuming 'images_directory' contains your image files
images_directory = "C:/Users/OVAK/Desktop/c/resim_düzenleme/test/test_images/"

photo_manager = PhotoManager()

# Update embeddings for new images and remove those that are no longer in the directory
photo_manager.update_embeddings(images_directory)

# Retrieve the embeddings for all images in the directory
embeddings = photo_manager.get_embeddings(images_directory)
print(embeddings)
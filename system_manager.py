import os
import numpy as np
from managers.config_manager import ConfigManager
from managers.photo_manager import PhotoManager
from managers.query_manager_2 import QueryManager

def main():
    # Step 1: Get user input for working folder and FAISS model
    working_folder = input("Enter the working folder path (e.g., /home/username/images): ").strip()
    faiss_model = input("Enter the FAISS model (IndexIVFPQ, IndexFlatL2, IndexIVFFlat): ").strip()

    # Step 2: Initialize ConfigManager and update settings.json
    config_manager = ConfigManager()
    config_manager.set_image_path(working_folder)
    try:
        config_manager.set_faiss_model(faiss_model)
    except ValueError:
        print("Invalid FAISS model. Exiting.")
        return
    
    # Step 3: Update embeddings for the images in the directory
    photo_manager = PhotoManager()
    print("Updating embeddings...")
    photo_manager.update_embeddings(working_folder)
    
    # Step 4: Get the image embeddings as a numpy array
    print("Fetching image embeddings...")
    image_embeddings, paths = photo_manager.get_embeddings(working_folder)
    
    if image_embeddings.size == 0:
        print("No embeddings found. Exiting.")
        return

    # Step 5: Initialize QueryManager with the selected FAISS model and embeddings
    query_manager = QueryManager(faiss_version=faiss_model, image_embeddings=image_embeddings,n_list=100, m = 8, n_bits = 8)
    
    # Step 6: Ask for a query to find similar images
    query_text = input("Enter a query to find similar images: ").strip()
    k = int(input("Enter the number of similar images to retrieve (k): "))

    # Step 7: Find similar images
    print("Finding similar images...")
    distances, indexes = query_manager.find_similars(query_text, k)
    
    # Step 8: Display the results
    print(f"Query: {query_text}")
    print(f"Top {k} similar images (Indexes): {indexes}")
    print(f"Distances: {distances}")

    for i, index in enumerate(indexes[0]):
        print(f"Image {i+1}: {paths[index]}")

if __name__ == "__main__":
    main()

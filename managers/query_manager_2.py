import clip
import torch
import re
import faiss
import numpy as np

# n_list: corresponds to the number of cells or clusters
# m: Number of subquantizers for PQ
# n_bits: Number of bits per subquantizer   

# image_embeddings should come as numpy array like 
# image_embeddings = image_embeddings.detach().cpu().numpy()

class QueryManager():
    
    def __init__(self, faiss_version, image_embeddings, n_list=2, m=2, n_bits=2):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)
        self.model.to(self.device)
        
        # Adjust n_list if there are too few image embeddings
        if image_embeddings.shape[0] < n_list:
            n_list = image_embeddings.shape[0]
        
        self.index = self.set_index(faiss_version, image_embeddings, n_list, m, n_bits, faiss.METRIC_INNER_PRODUCT)
        self.index.add(image_embeddings)
        
        
    def set_index(self, faiss_version, image_embeddings, n_list, m, n_bits, metric):
        
        dimension = image_embeddings.shape[1] 
        
        if faiss_version == 'IndexFlatL2':
            index = faiss.IndexFlatL2(dimension)
        
        elif faiss_version == 'IndexIVFFlat':
            quantizer = faiss.IndexFlatL2(dimension)
            index = faiss.IndexIVFFlat(quantizer, dimension, n_list, metric)
            if not index.is_trained:
                index.train(image_embeddings)
        
        elif faiss_version == 'IndexIVFPQ':
            quantizer = faiss.IndexFlatL2(dimension)
            index = faiss.IndexIVFPQ(quantizer, dimension, n_list, m, n_bits)
            if not index.is_trained:
                index.train(image_embeddings)
            
        return index

    
    def clean_text(self, text):
        text = text.lower()
        text = re.sub(r"[-()\"#/@;:<>{}+=~|.?,!,...$§^]", "", text)
        return text 
    
    
    def find_similars(self, query, k,threshold=0):
        query = self.clean_text(query)
        query = clip.tokenize([query]).to(self.device)
        query = self.model.encode_text(query)
        query = query.detach().cpu().numpy()
        distances, indexes = self.index.search(query, k)
        mask = distances >= threshold
    
        filtered_distances = [[]]
        filtered_indexes = [[]]
    
        # Iterate through the results and apply the mask for each element
        for i in range(len(distances[0])):  # Iterate through each value in the result
            if mask[0][i]:  # Check if it meets the threshold
                filtered_distances[0].append(distances[0][i])  # Keep valid distances
                filtered_indexes[0].append(indexes[0][i])  # Keep valid indexes

        return filtered_distances, filtered_indexes
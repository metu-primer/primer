import clip
import torch
import re
import faiss
import numpy as np

class QueryManager:
    def __init__(self, faiss_version, image_embeddings, n_list=100, m=8, n_bits=8):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model, _ = clip.load("ViT-B/32", device=self.device)
        self.index = self.set_index(faiss_version, image_embeddings) 
        self.index.add(image_embeddings)

    def set_index(self, faiss_version, image_embeddings):
        dimension = image_embeddings.shape[-1]
        if faiss_version == 'IndexFlatL2':
            index = faiss.IndexFlatL2(dimension)
        elif faiss_version == 'IndexIVFFlat':
            quantizer = faiss.IndexFlatL2(dimension)
            index = faiss.IndexIVFFlat(quantizer, dimension, self.n_list)
            index.train(image_embeddings)
        elif faiss_version == 'IndexIVFPQ':
            quantizer = faiss.IndexFlatL2(dimension)
            index = faiss.IndexIVFPQ(quantizer, dimension, self.n_list, self.m, self.n_bits)
            index.train(image_embeddings)
        return index

    def clean_text(self, text):
        return re.sub(r"[^a-zA-Z0-9]", " ", text.lower()).strip()

    def find_similars(self, query, k):
        query = self.clean_text(query)
        query = clip.tokenize([query]).to(self.device)
        query_features = self.model.encode_text(query).detach().cpu().numpy()
        distances, indexes = self.index.search(query_features, k)
        return indexes, distances  # Return both indexes and distances

import clip
import torch
import re
import faiss

# n_list: corresponds to the number of cells or clusters
# m: Number of subquantizers for PQ
# n_bits: Number of bits per subquantizer   

# image_embeddings should come as numpy array like 
# image_embeddings = image_embeddings.detach().cpu().numpy()

class QueryManager():
    
    def __init__(self, faiss_version, image_embeddings, n_list=100, m = 8, n_bits = 8):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)
        self.model.to(self.device)
        
        self.index = self.set_index(faiss_version, image_embeddings) 
        self.index.add(image_embeddings)
        
        self.n_list = n_list
        self.m = m
        self.n_bits = n_bits
        self.metric = faiss.METRIC_INNER_PRODUCT
        
    def set_index(self, faiss_version, image_embeddings):
        
        dimension = image_embeddings.shape[1] #.size(-1)
        
        if faiss_version == 'IndexFlatL2':
            index = faiss.IndexFlatL2(dimension)
        
        elif faiss_version == 'IndexIVFFlat':
            quantizer = faiss.IndexFlatL2(dimension)
            index = faiss.IndexIVFFlat(quantizer, dimension, self.n_list, self.metric)
            if not index.is_trained:
                index.train(image_embeddings)
        
        elif faiss_version == 'IndexIVFPQ':
            quantizer = faiss.IndexFlatL2(dimension)
            index = faiss.IndexIVFPQ(quantizer, dimension, self.n_list, self.m, self.n_bits)
            if not index.is_trained:
                index.train(image_embeddings)
            
        return index

    
    def clean_text(self, text):
        text = text.lower()
        text = re.sub(r"[-()\"#/@;:<>{}+=~|.?,!,...$§^]", "", text)
        return text 
    
    
    def find_similars(self, query, k):
        query = self.clean_text(query)
        query = clip.tokenize([query]).to(self.device)
        query = self.model.encode_text(query)
        query = query.detach().cpu().numpy()
        distances, indexes = self.index.search(query, k)
        return distances, indexes
        
    


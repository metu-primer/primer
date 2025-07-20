# Copyright © 2025
# Sinan Kalkan, Ahmet Kılavuz, Alperen Ovak, Ali Özçelik, Feyza Yavuz
# This file is part of the Image Search Engine project.
# Licensed under the Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)
# https://creativecommons.org/licenses/by-nc/4.0/

import clip
import torch
import re
import faiss
import numpy as np
from textblob import TextBlob

# n_list: corresponds to the number of cells or clusters
# m: Number of subquantizers for PQ
# n_bits: Number of bits per subquantizer   

# image_embeddings should come as numpy array like 
# image_embeddings = image_embeddings.detach().cpu().numpy()

class QueryManager():
    

    def __init__(self, faiss_version, image_embeddings,selected_device, threshold,n_list=100, m = 8, n_bits = 8):
        if selected_device == "cuda":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = "cpu"
        self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)
        self.model.to(self.device)
        
        self.index = self.start_faiss(image_embeddings)         
        self.quantizer = faiss.IndexFlatL2(image_embeddings.shape[1])
        
        self.n_list = n_list
        self.m = m
        self.n_bits = n_bits
        self.metric = faiss.METRIC_INNER_PRODUCT
        
    def start_faiss(self, image_embeddings):
        dimension = image_embeddings.shape[1]
        index = faiss.IndexFlatL2(dimension)
        index.add(image_embeddings)
        return index
        
    def set_index(self, faiss_version, image_embeddings):
        
        dimension = image_embeddings.size(-1)
        
        if faiss_version == 'IndexFlatL2':
            pass
        
        elif faiss_version == 'IndexIVFFlat':
            index = faiss.IndexIVFFlat(self.quantizer, dimension, self.n_list, self.metric)
            if not index.is_trained:
                index.train(image_embeddings)
        
        elif faiss_version == 'IndexIVFPQ':
            index = faiss.IndexIVFPQ(self.quantizer, dimension, self.n_list, self.m, self.n_bits)

            if not index.is_trained:
                index.train(image_embeddings)
            
        return index

    
    def clean_text(self, text):
        text = text.lower()
        text = re.sub(r"i'm", "i am", text) # replace "i'm" with "i am"
        text = re.sub(r"im", "i am", text)
        text = re.sub(r"ive", "i have", text)
        text = re.sub(r"he's", "he is", text)
        text = re.sub(r"she's", "she is", text)
        text = re.sub(r"that's", "that is", text)
        text = re.sub(r"what's", "what is", text)
        text = re.sub(r"where's", "where is", text)
        text = re.sub(r"how's", "how is", text)
        text = re.sub(r"won't", "will not", text)
        text = re.sub(r"wont", "will not", text)
        text = re.sub(r"won t", "will not", text)
        text = re.sub(r"didn't", "did not", text)
        text = re.sub(r"didnt", "did not", text)
        text = re.sub(r"didn t", "did not", text)
        text = re.sub(r"dont", "do not", text)
        text = re.sub(r"don t", "do not", text)
        text = re.sub(r"can't", "cannot", text)
        text = re.sub(r"cant", "cannot", text)
        text = re.sub(r"can t", "cannot", text)
        text = re.sub(r"\'ll", " will", text)
        text = re.sub(r"\'ve", " have", text)
        text = re.sub(r"\'re", " are", text)
        text = re.sub(r"\'d", " would", text)
        text = re.sub(r"n't", "not", text)
        text = re.sub(r"[-()\"#/@;:<>{}+=~|.?,!,...$§^]", "", text)
        return text 
    
    def check_and_suggest(self, text):
        blob = TextBlob(text)    
        suggestions = []
        for word in blob.words:        
            if word.correct():
                suggested_word = word.spellcheck()[0][0]  # Get the first suggested correction
                suggestions.append(suggested_word + ' ')
        suggestion = ''.join(suggestions)
        return suggestion[:-1]
    
    def find_similars(self, query, k,threshold=0):
        if threshold is None:
            print("Threshold is None, setting to default (0)")
            threshold = 0  # Assign default value
        query = self.clean_text(query)
        suggestion = self.check_and_suggest(query)
        query = clip.tokenize([query]).to(self.device)
        query = self.model.encode_text(query)
        query = query.detach().cpu().numpy()
        distances, indexes = self.index.search(query, k)

        scaled_distances = np.tanh(distances)
        mask = scaled_distances >= threshold
    
        filtered_distances = [[]]
        filtered_indexes = [[]]
    
        # Iterate through the results and apply the mask for each element
        for i in range(len(scaled_distances[0])):  # Iterate through each value in the result
            if mask[0][i]:  # Check if it meets the threshold
                filtered_distances[0].append(scaled_distances[0][i])  # Keep valid distances
                filtered_indexes[0].append(indexes[0][i])  # Keep valid indexes

        return filtered_distances, filtered_indexes, suggestion

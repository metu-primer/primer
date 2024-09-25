import torch
from transformers import CLIPProcessor, CLIPModel
from config_manager import ConfigManager
from photo_manager import PhotoManager
from query_manager import QueryManager

class SystemManager:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.config_manager = ConfigManager()
        self.photo_manager = PhotoManager()
        self.model, self.processor = self.load_model()

    def load_model(self):
        model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").to(self.device)
        processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
        return model, processor

    def handle_request(self, query_text, flags):
        # Load updated configuration
        updated_config = self.config_manager.update_features()
        
        # Get image embeddings from PhotoManager
        features = self.photo_manager.get_embeddings(updated_config['directory_path'])
        
        # Process query with QueryManager
        query_manager = QueryManager(updated_config['faiss_model'], features)
        result = query_manager.find_similars(query_text, k=5)  # Example with k=5
        
        return result

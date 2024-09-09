# System Manager
from config_manager import ConfigManager
from photo_manager import PhotoManager
from query_manager import QueryManager
import torch
from transformers import CLIPProcessor, CLIPModel
class SystemManager:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
        self.processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
        self.config_manager = ConfigManager()
        self.query_manager = QueryManager(self.model, self.processor)
        self.photo_manager = PhotoManager()

    def load_model(self, config):
        model = None
        processor = None
        return model, processor

    def handle_request(self, query_text, flags):
        # Send config to Config Manager
        updated_config = self.config_manager.update_features()
        # Load deep learning model according to config
        self.model, self.processor = self.load_model(updated_config)
        # Extract  / get features with Photo repo manager and send them to query manager
        features = self.photo_manager.get_embeddings(updated_config.directory_path)
        # Process query with Query Manager
        query = self.query_manager.process_query(query_text)
        # Handle result with Query Manager
        result = self.query_manager.handle_result(query,self.model,features,flags)

        return result
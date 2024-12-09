import os
import json

class ConfigManager:
    def __init__(self, config_path='../config/settings.json'):
        self.config_path = config_path
        self.config_dir = os.path.dirname(config_path)
        self.config = self.load_config()

    def get_image_path(self):
        return self.config.get("image_path", None)

    def set_image_path(self, path):
        recent_paths = self.config.get("recent_paths", [])
        recent_paths.insert(0, path)
        recent_paths = recent_paths[:3]
        self.config["recent_paths"] = recent_paths
        self.config["image_path"] = path
        self.save_config()

    def get_faiss_model(self):
        return self.config.get("faiss_model", None)

    def set_faiss_model(self, model):
        if model in ["IndexIVFPQ", "IndexFlatL2", "IndexIVFFlat"]:
            self.config["faiss_model"] = model
            self.save_config()
        else:
            raise ValueError("Invalid model type")

    def load_config(self):
        if not os.path.exists(self.config_path):
            # Ensure the directory exists
            if not os.path.exists(self.config_dir):
                os.makedirs(self.config_dir)

            # Create default config if the file doesn't exist
            return {
                "image_path": None,
                "recent_paths": [],
                "faiss_model": None
            }

        try:
            with open(self.config_path, 'r') as file:
                content = file.read().strip()
                return json.loads(content) if content else {
                    "image_path": None,
                    "recent_paths": [],
                    "faiss_model": None
                }
        except (FileNotFoundError, json.JSONDecodeError):
            return {
                "image_path": None,
                "recent_paths": [],
                "faiss_model": None
            }

    def save_config(self):
        with open(self.config_path, 'w') as file:
            json.dump(self.config, file, indent=4)

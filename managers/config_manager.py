import os
import json

class ConfigManager:
    def __init__(self, config_path='../config/settings.json'):
        self.config_path = config_path
        self.config = self.load_config()

    # one can use get_image_path and set_image_path to get and set the image path
    # and get_faiss_model and set_faiss_model to get and set the faiss model


    def get_image_path(self):
        return self.config.get("image_path", None)

    def set_image_path(self, path):
        # Get the current list of recently used paths
        recent_paths = self.config.get("recent_paths", [])
        recent_paths.insert(0, path)

        # Keep only the last 3 paths
        recent_paths = recent_paths[:3]

        # Update the config with the recent paths
        self.config["recent_paths"] = recent_paths

        # Set the image path
        self.config["image_path"] = path

        # Save the updated config
        self.save_config()
    
    def get_faiss_model(self):
        return self.config.get("faiss_model", None)

    def set_faiss_model(self, model):
        if model=="IndexIVFPQ" or model=="IndexFlatL2" or model=="IndexIVFFlat":
            # Set the model if it is valid
            self.config["faiss_model"] = model
            self.save_config()
        else:
            # Raise an exception if the model is invalid and print an error message
            print("Invalid model type. Please select from 'IndexIVFPQ', 'IndexFlatL2', 'IndexIVFFlat'")
            raise ValueError("Invalid model type")

    def load_config(self):
        try:
            with open(self.config_path, 'r') as file:
                content = file.read().strip()
                if content:  # Check if file is not empty
                    return json.loads(content)
                else:
                    # Return default config if file is empty
                    return {
                        "image_path": None,
                        "recent_paths": [],
                        "faiss_model": None
                    }
        except (FileNotFoundError, json.JSONDecodeError):
            # Return default config if file is not found or JSON is invalid
            return {
                "image_path": None,
                "recent_paths": [],
                "faiss_model": None
            }

    def save_config(self):
        with open(self.config_path, 'w') as file:
            json.dump(self.config, file, indent=4)




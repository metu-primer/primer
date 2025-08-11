# Copyright © 2025
# Sinan Kalkan, Ahmet Kılavuz, Alperen Ovak, Ali Özçelik, Feyza Yavuz
# This file is part of the Image Search Engine project.
# Licensed under the Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)
# https://creativecommons.org/licenses/by-nc/4.0/

import os
import json

class ConfigManager:
    def __init__(self, config_path='./config/settings.json'):
        self.config_path = config_path
        self.config_dir = os.path.dirname(config_path)
        self.config = self.load_config()

    def load_config(self):
        """Load the configuration from a JSON file, or create a default config if the file doesn't exist."""
        if not os.path.exists(self.config_path):
            if not os.path.exists(self.config_dir):
                os.makedirs(self.config_dir)  # Ensure the config directory exists
            
            return self.default_config()

        try:
            with open(self.config_path, 'r') as file:
                content = file.read().strip()
                return json.loads(content) if content else self.default_config()
        except (FileNotFoundError, json.JSONDecodeError):
            return self.default_config()

    def save_config(self):
        """Save the current configuration to a JSON file."""
        with open(self.config_path, 'w') as file:
            json.dump(self.config, file, indent=4)

    def default_config(self):
        """Return the default configuration dictionary."""
        return {
            "selectedIndex": "IndexFlatL2", #
            "url": None, #
            "k": 5, #
            "selectedDevice": "CPU", #
            "threshold": 0.5, #
            "savedUrls": [],
            "language": "en"
        }

    # Methods for existing configurations
    def get_image_path(self):
        return self.config.get("image_path", None)

    def set_image_path(self, path):
        savedUrls = self.config.get("savedUrls", [])
        savedUrls.insert(0, path)
        savedUrls = savedUrls[:3]
        self.config["savedUrls"] = savedUrls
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

    # New methods for last-used settings
    def get_last_settings(self):
        """Retrieve the last used settings."""
        return {
            "selectedIndex": self.config.get("selectedIndex"),
            "url": self.config.get("url"),
            "k": self.config.get("k"),
            "selectedDevice": self.config.get("selectedDevice"),
            "threshold": self.config.get("threshold"),
            "savedUrls": self.config.get("savedUrls"),
            "language": self.config.get("language"),
        }



    def set_last_settings(self, selected_index, url, k, selected_device, threshold, language):

        def update_saved_urls(url, saved_urls, max_length=10):
            if(url in saved_urls):
                saved_urls.remove(url)
            saved_urls = [url] + saved_urls

            # Keep only up to max_length items
            if len(saved_urls) > max_length:
                saved_urls = saved_urls[:max_length]

            return saved_urls

        # Prepend the URL to the savedUrls list
        saved_urls = update_saved_urls(url, self.config.get("savedUrls", []))

        self.config.update({
            "selectedIndex": selected_index,
            "url": url,
            "k": k,
            "selectedDevice": selected_device,
            "threshold": threshold,
            "savedUrls": saved_urls,
            "language": language
        })
        self.save_config()


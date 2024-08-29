# test_config_manager.py

import os
from config.config_manager import ConfigManager

# Initialize ConfigManager
config_path = 'config/settings.json'
config_manager = ConfigManager(config_path)

# Test: Set and Get Image Path
print("Testing: Set and Get Image Path")
config_manager.set_image_path('/test')
print("Image Path:", config_manager.get_image_path())  # Expected: '/path/to/images'

# Test: Check Features File
print("\nTesting: Check Features File")
feature_exists = config_manager.check_features_file()
print("Feature File Exists:", feature_exists)  # Expected: True or False depending on the existence

# Test: Set and Get FAISS Model
print("\nTesting: Set and Get FAISS Model")
config_manager.set_faiss_model('IndexIVFPQ')
print("FAISS Model:", config_manager.get_faiss_model())  # Expected: 'IndexIVFPQ'

# Clean up by resetting config to default
config_manager.set_image_path(None)
config_manager.set_faiss_model(None)
print("\nResetting Configuration")
print("Image Path after reset:", config_manager.get_image_path())  # Expected: None
print("FAISS Model after reset:", config_manager.get_faiss_model())  # Expected: None
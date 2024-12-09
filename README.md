# Image Search with Text Prompt

This is a React-based frontend application that allows users to input a text prompt and receive relevant images from a backend service. The app can display the images, and users can also download them as a ZIP file.

---

## Table of Contents
1. [Features](#features)  
2. [Prerequisites](#prerequisites)  
3. [Installation](#installation)
4. [Starting the Application](#starting-the-application)  
5. [Usage](#usage)  
6. [Dependencies](#dependencies)
7. [Function Flow](#function-flow)  
8. [Managers Overview](#managers-overview) 
---

## Features

- Text-based image search with configurable settings  
- URL management with local storage for quick access  
- Selection of different indexes for image retrieval  
- Display and download images returned from the backend as a ZIP file  

---

## Prerequisites

- Node.js and npm
- Python 3.x
- Flask (for the backend)
- Required Python packages: Flask, `requests`, etc. (see `app.py` for details)

---

## Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/blisgard/resim_duzenleme/tree/ui/ui
   
2. **Install frontend dependencies**
   ```bash
   npm install
3. **Install backend dependencies**
  Navigate to the backend directory (where app.py is located), then create and activate a virtual environment, and install dependencies.
  
  python -m venv venv
  source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
  pip install -r requirements.txt

---

## Starting the Application
1. **Start the backend server**
Run the Flask server in the backend directory.

python app.py
This should start a server on http://127.0.0.1:5000.

2. **Start the frontend development server**
In the frontend directory, run:
npm start
This will start the React app on http://localhost:3000.

---

## Usage
1. **Enter a Search Query**
In the input field, type your search prompt.
2. **Configure Settings**
Click the Settings button (gear icon) to open a modal where you can:
Select the index for image retrieval.
Specify the number of images to retrieve.
Enter or select a URL.
3. **Run the search**
Click the Search button to send your query to the backend. Results will be displayed as images below the button.
4. **Download Images**
You can download all returned images as a ZIP file by clicking the Download All as Zip button.


--- 

## Dependencies
1. **Frontend**
React
Ant Design
Axios
JSZip
FileSaver.js
2. **Backend**
diagrams
clip
torch
numpy
Pillow
tqdm
faiss-cpu

---
## Function Flow

The `system_manager` function is responsible for coordinating the operations of three primary managers: `ConfigManager`, `PhotoManager`, and `QueryManager`. Here is the step-by-step process of how these managers interact:

1. **ConfigManager**:  
   The process begins with initializing the `ConfigManager`. This manager handles the system's configuration settings. It sets the path to the image directory and updates the FAISS model being used. If the FAISS model is invalid, it raises an exception.

2. **PhotoManager**:  
   After the configuration is set, the `PhotoManager` is initialized. This manager is responsible for processing the images in the directory. First, it updates the image embeddings by scanning the images and calculating their feature vectors. These embeddings are later used in the similarity search. The embeddings are stored as a NumPy array and associated with the image paths.

3. **QueryManager**:  
   Next, the `QueryManager` is initialized with the FAISS model and image embeddings. This manager is in charge of performing the similarity search based on the input query text. It queries the FAISS index to find the `k` most similar images, returning the distances and indexes of the best matches.

4. **Image Retrieval and Conversion**:  
   Finally, the system uses the indexes returned by the `QueryManager` to load the corresponding images. The images are then converted into base64 format for easy transfer or display. If an image is in the RGBA mode, it is converted to RGB before processing.

## Managers Overview

### 1. `ConfigManager`
   - **Purpose**: Manages system configurations such as setting image paths and FAISS model.
   - **Key Functions**:
     - `set_image_path()`: Sets the path to the image directory.
     - `set_faiss_model()`: Sets the FAISS model for similarity search.

### 2. `PhotoManager`
   - **Purpose**: Handles image processing, including updating embeddings and fetching image data.
   - **Key Functions**:
     - `update_embeddings()`: Updates the image embeddings from the specified folder.
     - `get_embeddings()`: Fetches the stored embeddings and image paths.

### 3. `QueryManager`
   - **Purpose**: Performs the similarity search on the image embeddings using the FAISS model.
   - **Key Functions**:
     - `find_similars()`: Finds the `k` most similar images based on the input query.

## Example Usage

To use the system, provide a query text, the FAISS model, the directory containing the images, and the number of similar images (`k`) to retrieve.

```python
query_text = "a query text"
faiss_model = "IndexFlatL2"
working_folder = "/home/username/images"
k = 5
result_images = system_manager(query_text, faiss_model, working_folder, k)
for img in result_images:
    img.show()  # To display the images





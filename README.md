# Image Search Backend (Flask + FAISS + CLIP)

This backend provides a REST API for searching images using natural language queries. It leverages OpenAI's CLIP model for embedding images and text, and FAISS for efficient similarity search. The backend is designed to be used with a React frontend, but can also be accessed directly via HTTP requests.

---

## Project Structure

```
app.py                # Flask API entry point
system_manager.py     # Orchestrates the search pipeline
managers/
  config_manager.py   # Handles configuration and settings
  photo_manager.py    # Manages image embeddings
  query_manager_2.py  # Handles text queries and FAISS search
config/
  settings.json       # Stores last-used settings
data/                 # Image and embedding storage
test/                 # Test images and embeddings
requirements.txt      # Python dependencies
Dockerfile            # Docker build file
docker-compose.yaml   # Docker Compose setup
```

---

## Logic Overview

### 1. Configuration Management

- `ConfigManager` loads and saves system settings (index type, image folder, device, etc.) in `config/settings.json`.
- Settings are updated on each search and can be retrieved or set via API endpoints.

### 2. Image Embedding

- `PhotoManager` scans the image directory recursively.
- For each image, it generates a CLIP embedding and saves it as a `.npy` file next to the image.
- Embeddings are updated automatically when new images are added or removed.

### 3. Query Processing

- `QueryManager` loads all image embeddings.
- Receives a text query, cleans and spellchecks it, and encodes it using CLIP.
- Uses FAISS to find the most similar image embeddings based on the selected index type and threshold.
- Returns the top-k matching images.

### 4. System Orchestration

- `system_manager` (in `system_manager.py`) coordinates the above managers:
  1. Loads settings and image folder.
  2. Ensures embeddings are up-to-date.
  3. Runs the query and retrieves results.
  4. Returns images (as base64) and suggestions to the frontend.

### 5. API Endpoints

- `/predict` (POST): Main search endpoint. Accepts query, index type, folder, k, device, and threshold. Returns matching images and suggestions.
- `/settings` (GET/POST): Get or update last-used settings.
- `/select-folder` (GET): (Optional) Opens a folder dialog via Tkinter for selecting the image directory (used in desktop mode).

---

## Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/metu-primer/primer.git
cd primer
```

### 2. Python Environment

It is recommended to use a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate   # On Windows
```

### 3. Install Dependencies

**Option A: Automated Setup (Recommended)**
```bash
python setup.py
```
This script will automatically:
- Install all Python dependencies
- Download required NLTK data
- Download TextBlob corpora
- Verify the installation

**Option B: Manual Setup**
```bash
pip install --upgrade pip
pip install -r requirements.txt

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('brown')"

# Download TextBlob corpora
python -m textblob.download_corpora
```

### 4. (Optional) Download Test Images

Place your images in the `data/` directory or specify another folder when running the backend.

---

## Running the Backend

### Directly (Recommended for Development)

```bash
python app.py
```

- The Flask server will start at `http://127.0.0.1:5050` (or as configured).
- API endpoints are now available for the frontend or direct use.

### With Docker

Build and run using Docker Compose:

```bash
# Universal (works on most platforms)
docker-compose up --build

# Platform-specific (if needed)
docker-compose -f docker-compose.windows.yaml up --build  # Windows
docker-compose -f docker-compose.linux.yaml up --build    # Linux
```

- The backend will be available at `http://localhost:5050`.
- Your home directory is automatically mounted for cross-platform access.
- **Path Support**: The Docker container automatically handles paths for:
  - **macOS**: `/Users/username/folder` → `/app/host_home/folder`  
  - **Linux**: `/home/username/folder` → `/app/host_home/folder`
  - **Windows**: `C:\Users\username\folder` → `/app/host_home/folder`

**Docker Path Examples:**
```json
// macOS
{"url": ["/Users/ovak/Pictures/my-images"]}

// Linux  
{"url": ["/home/ovak/Pictures/my-images"]}

// Windows (use forward slashes in JSON)
{"url": ["C:/Users/ovak/Pictures/my-images"]}
```

---

## Usage

### Search Request Example

Send a POST request to `/predict` with JSON:

```json
{
   "k": 2,
   "query": "your query",
   "selectedDevice" : "cpu",
   "selectedIndex" :"IndexFlatL2",
   "threshold" : 0.13,
   "url" : ["yourpath"]
}
```

- Returns a list of matching images (base64-encoded), the used settings, and any warnings.

### Settings

- Settings are automatically saved after each search by config manager.
- You can retrieve or update them via the `/settings` endpoint.

---

## Key Points

- **Embeddings**: Each image gets a `.npy` embedding file. Embeddings are updated automatically.
- **Index Types**: Supports FAISS `IndexFlatL2`, `IndexIVFPQ`, and `IndexIVFFlat`.
- **Device**: Can run on CPU or GPU (if available and selected).
- **Threshold**: Controls similarity filtering.
- **Persistent Settings**: Last-used settings are saved and reused.

---

## Troubleshooting

### Common Issues

#### NLTK/TextBlob Data Missing
If you see errors like "missing some required data for this feature":

**Quick Fix:**
```bash
python setup.py
```

**Manual Fix:**
```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('brown')"
python -m textblob.download_corpora
```

#### Other Issues
- Ensure the image directory is populated before searching.
- If using GPU, make sure PyTorch and CUDA are properly installed.
- For Docker, ensure the `data/` directory is mounted and accessible.
- Make sure your image folder path is correct and accessible.

#### Docker Cross-Platform Issues

**Path Not Found in Container:**
- On **Windows**: Use forward slashes in JSON: `C:/Users/...` instead of `C:\Users\...`
- On **Linux**: Ensure the path is under your home directory (`/home/username/...`)
- On **macOS**: Ensure the path is under `/Users/username/...`

**Docker Compose Issues:**
- If default `docker-compose.yaml` doesn't work, try platform-specific versions:
  - Windows: `docker-compose -f docker-compose.windows.yaml up --build`
  - Linux: `docker-compose -f docker-compose.linux.yaml up --build`

**Permissions Issues (Linux):**
- If you get permission errors, ensure your user has Docker permissions:
  ```bash
  sudo usermod -aG docker $USER
  # Then log out and back in
  ```

---

## License

This project is licensed under the [Creative Commons Attribution-NonCommercial 4.0 International License](https://creativecommons.org/licenses/by-nc/4.0/).

---

For questions or contributions, please contact the maintainers or open a pull request.

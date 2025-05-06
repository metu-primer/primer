# Image Search with Text Prompt

This repository includes both the **frontend (React)** and **backend (Flask/Python)** components of an image search application powered by text prompts. Users can search for images using natural language and retrieve results based on FAISS similarity matching.

---

## 📦 Project Structure

```
primerUI/
├── frontend/     # React UI application
├── app.py        # Flask backend entry point
├── config/       # Configuration files
├── managers/     # Core logic (embedding, querying, etc.)
├── test/         # Backend test scripts
└── requirements.txt
```

---

## ⚙️ Installation

### UI Setup (Frontend)

```bash
# Clone the repository
git clone https://github.com/metu-primer/primerUI.git
cd primerUI

# Install frontend dependencies
npm install
```

### Backend Setup (Python)

```bash
# Create and activate virtual environment (optional but recommended)
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install backend dependencies
pip install -r requirements.txt
```

---

## 🚀 Starting the Application

### 1. Start the Backend Server

Run the backend server:

```bash
python app.py
```

This will start the Flask backend on `http://127.0.0.1:5000`.

### 2. Start the Frontend React App

In the project root (where `package.json` is):

```bash
npm start
```

This will open the React application at `http://localhost:3000`.

---

## 🧠 Usage Guide

### Step 1: Enter Search Query

Type your desired search phrase in the input field on the homepage.

### Step 2: Configure Settings

Click on the **Settings** icon to configure:

* FAISS index type (e.g., IndexIVFPQ, IndexFlatL2)
* Number of images to display
* Input folder or URL
* Threshold value
* Whether to use CPU or GPU

### Step 3: Run Search

Click the **Search** button. The query will be sent to the backend and matching images will appear below.

### Step 4: Download Results

Click **Download All as Zip** to save retrieved images locally.

---

## 📦 Dependencies

### Frontend

* React
* Ant Design
* Axios
* JSZip
* FileSaver.js

### Backend

* Flask
* faiss-cpu
* clip
* numpy
* Pillow
* tqdm
* diagrams

---

## 🔄 Function Flow

The `system_manager` function in `system_manager.py` handles the high-level process:

1. **ConfigManager**

   * Loads system settings, image folder path, FAISS index.

2. **PhotoManager**

   * Reads all images in the folder.
   * Generates and stores embeddings.

3. **QueryManager**

   * Takes user text query.
   * Finds similar images using FAISS index.

4. **Returns**

   * Matched image paths in base64 format to the frontend.

---

## 🧩 Example Backend Usage

```python
query_text = "a dog playing frisbee"
faiss_model = "IndexFlatL2"
working_folder = "/path/to/images"
k = 5

from system_manager import system_manager
result_images = system_manager(query_text, faiss_model, working_folder, k)
for img in result_images:
    img.show()
```

---

## 📝 Notes

* Ensure that the image folder is populated before searching.
* Model selection and indexing must be consistent with uploaded embeddings.
* CPU usage is default; switch to GPU only if it's supported and available.

---

For questions or contributions, feel free to contact the maintainers or open a pull request.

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

## Structure





# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set a working directory
WORKDIR /app

# Set environment variable to indicate Docker environment
ENV DOCKER_ENV=true

# Install system dependencies including git
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download NLTK and TextBlob corpora (ignore errors if they fail)
RUN python -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('brown', quiet=True)" || true
RUN python -m textblob.download_corpora || true

# Copy your application code
COPY . .

# Expose Flask’s default port
EXPOSE 5000

# Run the app
CMD ["python", "app.py"]

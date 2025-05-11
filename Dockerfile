# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set a working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy your application code
COPY . .

# Expose Flask’s default port
EXPOSE 5000

# Run the app
CMD ["python", "app.py"]

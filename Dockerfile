# Use a lightweight Python base image
FROM python:3.11-slim

# Set the working directory
WORKDIR /app

# Copy and install dependencies first (caches them for faster rebuilds)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy your script
COPY handler.py .

# Command to run the serverless handler
CMD ["python", "-u", "handler.py"]
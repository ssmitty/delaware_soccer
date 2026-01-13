# Use Python 3.11 slim image as base
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=app.py

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY prediction_model.py .
COPY templates/ ./templates/
COPY database_schema.sql .

# Copy database and model files if they exist (optional - can be mounted as volumes)
COPY ud_soccer_games.db* ./
COPY ud_soccer_model.pkl* ./

# Create directories for templates and static if they don't exist
RUN mkdir -p templates static

# Expose the port the app runs on
EXPOSE 5001

# Run the application
CMD ["python", "app.py"]

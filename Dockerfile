# Use an official Python runtime as a parent image
FROM python:3.12-slim

# Set environment variables
# PYTHONDONTWRITEBYTECODE: Prevents Python from writing pyc files to disc
# PYTHONUNBUFFERED: Prevents Python from buffering stdout and stderr
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src

# Set the working directory in the container
WORKDIR /app

# Install system dependencies (optional, but good for some python packages)
# RUN apt-get update && apt-get install -y --no-install-recommends gcc && \
#     apt-get clean && \
#     rm -rf /var/lib/apt/lists/*

# Install python dependencies
# Copy only requirements.txt first to leverage Docker cache
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Create a non-root user and switch to it for security
RUN adduser --disabled-password --gecos '' appuser
USER appuser

# Expose the port the app runs on
EXPOSE 8000

# Command to run the application
# We use src.main:app because the code is in src/ directory
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]

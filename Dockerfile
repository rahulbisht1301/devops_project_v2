# Use a slim Python base image to keep the container small and predictable.
FROM python:3.11-slim

# Prevent Python from writing .pyc files and force unbuffered logs.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory inside the container.
WORKDIR /app

# Install only the Python dependencies first so Docker can cache them well.
COPY app/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy the application code and the trained model into the image.
COPY app/ /app/

# Expose the FastAPI port.
EXPOSE 8000

# Start the API with Uvicorn.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]


FROM python:3.11-slim

WORKDIR /app

# Install Flask
RUN pip install --no-cache-dir flask

# Copy dashboard files
COPY app.py ./
COPY templates/ ./templates/

# Expose port 5000
EXPOSE 5000

# Run dashboard
CMD ["python", "app.py"]

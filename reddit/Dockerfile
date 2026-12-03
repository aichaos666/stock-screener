# Use a lightweight python runtime environment
FROM python:3.11-slim

WORKDIR /app

# Install package dependencies
COPY reddit/requirements.txt .
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt

RUN useradd -r -u 1000 -g uucp stockscanner
USER stockscanner

# Bundle scripts into image layer
COPY reddit/download.py .

# Launch command
# Not needed when command is defined in compose file
CMD ["python", "download.py"]

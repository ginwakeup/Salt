FROM python:3.10-slim

# Install curl + install uv directly from binary release
RUN python -m pip install uv

WORKDIR /app

# Copy project files
COPY . .

# Install dependencies with uv
RUN python -m uv pip install .

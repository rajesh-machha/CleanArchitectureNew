# FastAPI Order Service

## Description

This is a FastAPI-based order service.

## Requirements

- Python 3.11
- Docker
- Docker Compose

## Setup

1.  Clone the repository.
2.  Create a virtual environment: `python -m venv venv`
3.  Activate the virtual environment: `source venv/bin/activate` (Linux/macOS) or `venv\Scripts\activate` (Windows)
4.  Install dependencies: `pip install -r requirements.txt`
5.  Run the application: `docker-compose up`

## Endpoints

-   `/health`: Health check endpoint.
-   `/auth/token`: Authentication endpoint.
-   `/orders`: Order management endpoints.

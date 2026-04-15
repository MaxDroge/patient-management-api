# Patient Management API

This project is a RESTful API for managing patient records. It allows users to create, view, update, and delete patient information, making it a strong example of backend development with Python, FastAPI, and SQLite.

## Features

- Create patient records
- View all patients
- View a single patient by ID
- Update patient details
- Delete patient records
- Validate input fields such as name, email, and phone number

## Tech Used

- Python
- FastAPI
- SQLite
- SQLAlchemy
- Pydantic

## How to Run

1. Install dependencies:
   pip install -r requirements.txt

2. Start the server:
   uvicorn main:app --reload

3. Open API docs:
   http://127.0.0.1:8000/docs
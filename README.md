# Quizz generation using FastAPI & Uvicorn

## Overview
This project uses an API to generate quizzes and create new questions, through a Uvicorn web server & FastAPI.

## Requirements
Located in the `requirements.txt`

## Setup
1. Clone the repo
    ```bsh
    git clone XXX
    ```

2. Create & activate `virtualenv` 
    ```bsh
    python3 -m venv .venv
    source .venv/bin/activate
    ```

3. Install the dependencies 
    ```bsh
    pip install -r requirements.txt
    ```

4. Set Uvicorn web server with `main.py` as base
    ```bsh
    uvicorn main:api --reload
    ```

5. Access the API through web browser:
- check if API is running: http://127.0.0.1:8000/
- API documentation : http://127.0.0.1:8000/docs
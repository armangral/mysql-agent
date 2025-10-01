# LangChain SQL Agent API

This is a production-ready FastAPI application that serves a conversational SQL agent powered by LangChain.

## Setup and Installation

1.  **Install Dependencies:**
    ```bash
    poetry install
    ```

2.  **Configure Environment:**
    - Copy the `.env.example` to `.env`.
    - Update `.env` with your `DATABASE_URL` and `OPENAI_API_KEY`.

3.  **Database Migrations:**
    - Generate the initial migration:
      ```bash
      alembic revision --autogenerate -m "Initial schema"
      ```
    - Apply the migration:
      ```bash
      alembic upgrade head
      ```

4.  **Run the Application:**
    ```bash
    uvicorn app.main:app --reload
    ```

The API documentation will be available at `http://127.0.0.1:8000/docs`.
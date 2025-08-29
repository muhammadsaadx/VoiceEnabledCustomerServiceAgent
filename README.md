
### Prerequisites


-   **Python 3.x**
-   **Node.js & npm**


#### Backend (FastAPI)

1.  Navigate to the backend source directory:
    ```bash
    cd backend/src
    ```
2.  Install the required Python dependencies:
    ```bash
    pip install -r ../requirements.txt
    ```
3.  Start the FastAPI server:
    ```bash
    uvicorn main:app --reload
    ```
    The backend will be running on `http://127.0.0.1:8000`.

#### Frontend (Vite)

1.  Navigate to the frontend directory:
    ```bash
    cd frontend
    ```
2.  Install npm dependencies:
    ```bash
    npm install
    ```
3.  Start the development server:
    ```bash
    npm run dev
    ```
    The frontend will be available at `http://localhost:5173`.


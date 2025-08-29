# ==============================
# Backend (FastAPI)
# ==============================

# 1. Move into backend/src
cd backend/src

# 2. Install Python dependencies
pip install -r ../requirements.txt

# 3. Run the FastAPI server with Uvicorn
uvicorn main:app --reload


# ==============================
# Frontend
# ==============================

# 1. Move into frontend folder
cd frontend

# 2. Install dependencies
npm install

# 3. Start the development server
npm run dev

# The frontend will run on http://localhost:5173 (Vite default)
# The backend runs on http://127.0.0.1:8000

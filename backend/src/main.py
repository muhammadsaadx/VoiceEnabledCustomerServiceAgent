from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from chat.router import router

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # adjust for frontend host
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount router (all endpoints will be prefixed with /routes)
app.include_router(router, prefix="/routes")

# Root endpoint
@app.get("/")
def read_root():
    return {"message": "Health Check"}

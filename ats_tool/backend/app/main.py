from dotenv import load_dotenv
load_dotenv()  # Load .env file

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import job, candidate, match, optimize

# ... rest
app = FastAPI(title="ATS Tool")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(job.router)
app.include_router(candidate.router)
app.include_router(match.router)
from .routers import job, candidate, match, optimize  # add optimize

# ... inside app creation
app.include_router(optimize.router)
@app.get("/")
def root():
    return {"message": "ATS Tool API"}


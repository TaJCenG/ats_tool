from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import schemas, models
from ..database import SessionLocal
from ..services.matcher import match

router = APIRouter(prefix="/matches", tags=["matches"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/")
def create_match(match_req: schemas.MatchRequest, db: Session = Depends(get_db)):
    # Fetch job and candidate from DB
    job = db.query(models.JobDescription).filter(models.JobDescription.id == match_req.job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    candidate = db.query(models.Candidate).filter(models.Candidate.id == match_req.candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    # Convert JSON strings to Pydantic objects
    jd_data = schemas.JDOutput(**job.jd_json)
    candidate_data = schemas.CandidateOutput(**candidate.candidate_json)

    # Step 3: match
    match_result = match(jd_data, candidate_data)

    # Store result
    db_match = models.MatchResult(
        job_id=match_req.job_id,
        candidate_id=match_req.candidate_id,
        match_json=match_result.dict()
    )
    db.add(db_match)
    db.commit()
    db.refresh(db_match)

    return match_result
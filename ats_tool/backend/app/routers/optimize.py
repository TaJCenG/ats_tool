from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from .. import schemas, models
from ..database import SessionLocal
from ..services.optimizer import optimize_resume
from ..services.scorer import score_resume
from ..services.formatter import format_resume
import io
from fastapi.responses import StreamingResponse
from ..services.pdf_generator import generate_pdf_from_html, format_resume_to_html
router = APIRouter(prefix="/optimize", tags=["optimize"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/")
def run_optimization(
    job_id: int = Query(...),
    candidate_id: int = Query(...),
    db: Session = Depends(get_db)
):
    # Fetch job and candidate
    job = db.query(models.JobDescription).filter(models.JobDescription.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    candidate = db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    # Fetch match result (should exist, but if not, we could compute on the fly)
    match = db.query(models.MatchResult).filter(
        models.MatchResult.job_id == job_id,
        models.MatchResult.candidate_id == candidate_id
    ).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found. Please run match first.")

    jd_data = schemas.JDOutput(**job.jd_json)
    candidate_data = schemas.CandidateOutput(**candidate.candidate_json)
    match_data = schemas.MatchOutput(**match.match_json)

    # Step 4: Optimize
    optimized = optimize_resume(candidate_data, jd_data, match_data)

    # Step 5: Score
    score_result = score_resume(jd_data, optimized)

    # Step 6: Format
    formatted_text = format_resume(optimized)

    return {
        "optimized": optimized,
        "score": score_result,
        "formatted": formatted_text
    }

@router.get("/pdf/{job_id}/{candidate_id}")
def download_pdf(
    job_id: int,
    candidate_id: int,
    db: Session = Depends(get_db)
):
    # Fetch job, candidate, match (same as in POST)
    job = db.query(models.JobDescription).filter(models.JobDescription.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    candidate = db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    match = db.query(models.MatchResult).filter(
        models.MatchResult.job_id == job_id,
        models.MatchResult.candidate_id == candidate_id
    ).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found. Please run match first.")

    jd_data = schemas.JDOutput(**job.jd_json)
    candidate_data = schemas.CandidateOutput(**candidate.candidate_json)
    match_data = schemas.MatchOutput(**match.match_json)

    # Re-optimize (or we could store optimized data, but for simplicity)
    from ..services.optimizer import optimize_resume
    from ..services.scorer import score_resume
    from ..services.formatter import format_resume

    optimized = optimize_resume(candidate_data, jd_data, match_data)
    formatted_text = format_resume(optimized)

    # Generate HTML and PDF
    html = format_resume_to_html(formatted_text)
    pdf_bytes = generate_pdf_from_html(html)

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=resume_{job_id}_{candidate_id}.pdf"}
    )
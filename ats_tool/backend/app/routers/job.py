from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from .. import schemas, models
from ..database import SessionLocal
from ..services.jd_analyzer import analyze_jd
from ..services.file_parser import extract_text_from_file
import logging

router = APIRouter(prefix="/jobs", tags=["jobs"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/")
def create_job(job: schemas.JDRequest, db: Session = Depends(get_db)):
    # ... existing code ...
    jd_structured = analyze_jd(job.text)
    db_job = models.JobDescription(raw_text=job.text, jd_json=jd_structured.dict())
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return {"id": db_job.id, "analysis": jd_structured}


@router.post("/upload")
async def upload_job(
        file: UploadFile = File(...),
        db: Session = Depends(get_db)
):
    """Upload a PDF/DOCX file containing a job description."""
    content = await file.read()
    try:
        text = extract_text_from_file(content, file.content_type)
    except Exception as e:
        logging.error(f"Failed to extract text: {e}")
        raise HTTPException(status_code=400, detail="Could not extract text from file")

    # Reuse existing logic
    jd_structured = analyze_jd(text)
    db_job = models.JobDescription(raw_text=text, jd_json=jd_structured.dict())
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return {"id": db_job.id, "analysis": jd_structured}
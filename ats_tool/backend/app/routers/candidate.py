import logging

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from .. import crud, schemas, models
from ..database import SessionLocal
from ..services.file_parser import extract_text_from_file
from ..services.resume_parser import parse_resume

router = APIRouter(prefix="/candidates", tags=["candidates"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/")
def create_candidate(resume: schemas.ResumeRequest, db: Session = Depends(get_db)):
    # Step 2: parse resume
    parsed = parse_resume(resume.text)

    db_candidate = models.Candidate(
        raw_resume=resume.text,
        candidate_json=parsed.dict()
    )
    db.add(db_candidate)
    db.commit()
    db.refresh(db_candidate)

    return {"id": db_candidate.id, "parsed": parsed}


@router.post("/upload")
async def upload_resume(
        file: UploadFile = File(...),
        db: Session = Depends(get_db)
):
    content = await file.read()
    try:
        text = extract_text_from_file(content, file.content_type)
    except Exception as e:
        logging.error(f"Failed to extract text: {e}")
        raise HTTPException(status_code=400, detail="Could not extract text from file")

    parsed = parse_resume(text)
    db_candidate = models.Candidate(raw_resume=text, candidate_json=parsed.dict())
    db.add(db_candidate)
    db.commit()
    db.refresh(db_candidate)
    return {"id": db_candidate.id, "parsed": parsed}
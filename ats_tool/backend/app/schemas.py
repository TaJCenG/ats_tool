from pydantic import BaseModel
from typing import List, Optional, Any, Dict

# Step 1
class JDOutput(BaseModel):
    required_skills: List[str] = []
    tools: List[str] = []
    soft_skills: List[str] = []
    experience_level: str = ""
    keywords: List[str] = []

# Step 2
class ExperienceItem(BaseModel):
    role: str = ""
    technologies: List[str] = []
    bullets: List[str] = []

class CandidateOutput(BaseModel):
    skills: List[str] = []
    experience: List[ExperienceItem] = []
    projects: List[str] = []

# Step 3
class MatchOutput(BaseModel):
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    weak_experience: List[str] = []

# Step 4
class OptimizedOutput(BaseModel):
    optimized_experience: List[Dict[str, Any]] = []
    optimized_projects: List[str] = []
    optimized_skills: List[str] = []

# Step 5
class ScoreOutput(BaseModel):
    score: int = 0
    missing_keywords: List[str] = []
    improvements: List[str] = []

# Step 6 is plain text, no schema needed.

# API request/response
class JDRequest(BaseModel):
    text: str

class ResumeRequest(BaseModel):
    text: str

class MatchRequest(BaseModel):
    job_id: int
    candidate_id: int
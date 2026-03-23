from ..schemas import JDOutput, CandidateOutput, MatchOutput
from .ai_client import get_ai_client

def match(jd: JDOutput, candidate: CandidateOutput) -> MatchOutput:
    client = get_ai_client()
    if client is None:
        return dummy_match(jd, candidate)

    system_prompt = "You are an expert resume-job matcher. Output only valid JSON."
    prompt = f"""
Compare the job description requirements and the candidate's resume data.
Identify:
- matched_skills: array of strings (skills from the job that the candidate has)
- missing_skills: array of strings (skills from the job that the candidate lacks)
- weak_experience: array of strings (list of weak areas, e.g., "not enough years", "no experience with tool X", "vague descriptions")

Job Data:
{jd.model_dump_json()}

Candidate Data:
{candidate.model_dump_json()}

Respond with ONLY the JSON object, no other text.
"""
    try:
        return client.structured_completion(prompt, MatchOutput, system_prompt)
    except Exception as e:
        print(f"AI failed: {e}, using dummy")
        return dummy_match(jd, candidate)

def dummy_match(jd: JDOutput, candidate: CandidateOutput) -> MatchOutput:
    matched = [s for s in jd.required_skills if s in candidate.skills]
    missing = [s for s in jd.required_skills if s not in candidate.skills]
    weak = []
    if not candidate.experience:
        weak.append("No work experience listed")
    elif len(candidate.experience) == 1 and len(candidate.experience[0].bullets) < 2:
        weak.append("Limited experience details")

    return MatchOutput(
        matched_skills=matched,
        missing_skills=missing,
        weak_experience=weak
    )
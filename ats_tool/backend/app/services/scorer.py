from ..schemas import JDOutput, OptimizedOutput, ScoreOutput
from .ai_client import get_ai_client

def score_resume(jd: JDOutput, optimized: OptimizedOutput) -> ScoreOutput:
    client = get_ai_client()
    if client is None:
        return dummy_score_resume(jd, optimized)

    system_prompt = "You are an ATS scoring expert. Output only valid JSON."
    prompt = f"""
Score the candidate's optimized resume against the job description.
Return a ScoreOutput object with:
- score: integer 0-100 (based on keyword match, relevance, completeness)
- missing_keywords: array of strings (important keywords from the job that are missing in the resume)
- improvements: array of strings (suggestions to improve the score)

Job Description:
{jd.model_dump_json()}

Optimized Resume:
{optimized.model_dump_json()}

Respond with ONLY the JSON object.
"""
    try:
        return client.structured_completion(prompt, ScoreOutput, system_prompt)
    except Exception as e:
        print(f"AI failed: {e}, using dummy")
        return dummy_score_resume(jd, optimized)

def dummy_score_resume(jd: JDOutput, optimized: OptimizedOutput) -> ScoreOutput:
    total_skills = len(jd.required_skills)
    if total_skills == 0:
        match_ratio = 1.0
    else:
        matched = sum(1 for s in jd.required_skills if s in optimized.optimized_skills)
        match_ratio = matched / total_skills

    exp_bonus = min(0.2, len(optimized.optimized_experience) * 0.1)
    proj_bonus = min(0.2, len(optimized.optimized_projects) * 0.1)

    score = int((match_ratio * 0.8 + exp_bonus + proj_bonus) * 100)
    score = min(100, max(0, score))

    missing = [s for s in jd.required_skills if s not in optimized.optimized_skills]

    improvements = []
    if match_ratio < 0.5:
        improvements.append("Add more required skills")
    if len(optimized.optimized_experience) == 0:
        improvements.append("Include work experience section")
    if len(optimized.optimized_projects) == 0:
        improvements.append("Add projects to showcase skills")

    return ScoreOutput(
        score=score,
        missing_keywords=missing,
        improvements=improvements
    )
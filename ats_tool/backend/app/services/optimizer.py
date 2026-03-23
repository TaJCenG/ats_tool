from typing import List, Dict, Any
from ..schemas import CandidateOutput, JDOutput, MatchOutput, OptimizedOutput
from .ai_client import get_ai_client

def optimize_resume(candidate: CandidateOutput, jd: JDOutput, match: MatchOutput) -> OptimizedOutput:
    client = get_ai_client()
    if client is None:
        return dummy_optimize_resume(candidate, jd, match)

    system_prompt = "You are an expert resume optimizer. Output only valid JSON."
    prompt = f"""
Given the candidate's current resume, the job description, and the match analysis, optimize the resume:
- Improve bullet points by using action verbs and adding metrics (if reasonable).
- Emphasize matched skills.
- Do NOT include missing skills (if they aren't in the candidate's skills, don't add them).
- Strengthen weak areas using better wording, but keep it truthful.

Candidate Resume:
{candidate.model_dump_json()}

Job Description:
{jd.model_dump_json()}

Match Analysis:
{match.model_dump_json()}

Return an OptimizedOutput object with:
- optimized_experience: array of objects (role, technologies, bullets)
- optimized_projects: array of strings
- optimized_skills: array of strings

Respond with ONLY the JSON object.
"""
    try:
        return client.structured_completion(prompt, OptimizedOutput, system_prompt)
    except Exception as e:
        print(f"AI failed: {e}, using dummy")
        return dummy_optimize_resume(candidate, jd, match)

def dummy_optimize_resume(candidate: CandidateOutput, jd: JDOutput, match: MatchOutput) -> OptimizedOutput:
    optimized_experience = []
    for exp in candidate.experience:
        optimized_bullets = []
        for bullet in exp.bullets:
            if not bullet[0].isupper() and not bullet.startswith("•"):
                bullet = "Developed " + bullet.lower()
            if "improved" in bullet.lower() and "by" not in bullet.lower():
                bullet += " by 20%"
            optimized_bullets.append(bullet)
        optimized_experience.append({
            "role": exp.role,
            "technologies": exp.technologies,
            "bullets": optimized_bullets
        })

    optimized_projects = []
    for proj in candidate.projects:
        if not proj[0].isupper():
            proj = "Built " + proj.lower()
        if "users" not in proj.lower():
            proj += " serving 1000+ users"
        optimized_projects.append(proj)

    optimized_skills = candidate.skills.copy()

    return OptimizedOutput(
        optimized_experience=optimized_experience,
        optimized_projects=optimized_projects,
        optimized_skills=optimized_skills
    )
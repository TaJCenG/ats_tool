import re
from ..schemas import CandidateOutput, ExperienceItem
from .ai_client import get_ai_client

def parse_resume(text: str) -> CandidateOutput:
    client = get_ai_client()
    if client is None:
        return dummy_parse_resume(text)

    system_prompt = "You are an expert resume parser. Output only valid JSON."
    prompt = f"""
Extract the following information from the resume as a JSON object:
- skills: array of strings (technical skills, programming languages, tools)
- experience: array of objects, each with:
    - role: string
    - technologies: array of strings
    - bullets: array of strings (key achievements)
- projects: array of strings (short project descriptions)

The JSON object must have these exact keys.

Resume:
{text}

Respond with ONLY the JSON object, no other text.
"""
    try:
        return client.structured_completion(prompt, CandidateOutput, system_prompt)
    except Exception as e:
        print(f"AI failed: {e}, using dummy")
        return dummy_parse_resume(text)

def dummy_parse_resume(text: str) -> CandidateOutput:
    skills = []
    experience = []
    projects = []

    text_lower = text.lower()
    if "python" in text_lower:
        skills.append("Python")
    if "java" in text_lower:
        skills.append("Java")
    if "javascript" in text_lower:
        skills.append("JavaScript")

    # Look for "Experience" section
    exp_section = re.search(r'Experience(.*?)(Projects|Education|$)', text, re.IGNORECASE | re.DOTALL)
    if exp_section:
        exp_text = exp_section.group(1)
        bullets = re.findall(r'[•\-]\s*(.*?)(?=[•\-]|$)', exp_text, re.DOTALL)
        # just take first few as example
        exp_item = ExperienceItem(
            role="Software Developer",
            technologies=skills,
            bullets=[b.strip() for b in bullets[:2]]
        )
        experience.append(exp_item)

    # Projects section
    proj_section = re.search(r'Projects(.*?)(Experience|Education|$)', text, re.IGNORECASE | re.DOTALL)
    if proj_section:
        proj_text = proj_section.group(1)
        proj_bullets = re.findall(r'[•\-]\s*(.*?)(?=[•\-]|$)', proj_text, re.DOTALL)
        projects = [p.strip() for p in proj_bullets[:2]]

    return CandidateOutput(
        skills=skills,
        experience=experience,
        projects=projects
    )
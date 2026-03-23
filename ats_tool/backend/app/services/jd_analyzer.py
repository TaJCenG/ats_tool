import re
from ..schemas import JDOutput
from .ai_client import get_ai_client

def analyze_jd(text: str) -> JDOutput:
    client = get_ai_client()
    if client is None:
        return dummy_analyze_jd(text)

    system_prompt = "You are an expert job description analyzer. Output only valid JSON."
    prompt = f"""
Extract the following information from the job description as a JSON object:
- required_skills: array of strings (hard/technical skills)
- tools: array of strings (tools, frameworks, software)
- soft_skills: array of strings (interpersonal or soft skills)
- experience_level: string (e.g., "Junior", "Mid-level", "Senior", "Lead", or years)
- keywords: array of strings (10-15 important keywords)

The JSON object must have these exact keys.

Job Description:
{text}

Respond with ONLY the JSON object, no other text.
"""
    try:
        result = client.structured_completion(prompt, JDOutput, system_prompt)
        print(f"STRUCTURED COMPLETION RETURNED: {result}")
        return result
    except Exception as e:
        print(f"AI failed: {e}, using dummy")
        return dummy_analyze_jd(text)

def dummy_analyze_jd(text: str) -> JDOutput:
    # Simple regex-based extraction
    skills = []
    tools = []
    soft = []
    keywords = []
    level = ""

    if "python" in text.lower():
        skills.append("Python")
    if "java" in text.lower():
        skills.append("Java")
    if "javascript" in text.lower():
        skills.append("JavaScript")
    if "react" in text.lower():
        tools.append("React")
    if "node" in text.lower():
        tools.append("Node.js")
    if "team" in text.lower():
        soft.append("Teamwork")
    if "communication" in text.lower():
        soft.append("Communication")

    if "senior" in text.lower():
        level = "Senior"
    elif "junior" in text.lower():
        level = "Junior"
    else:
        level = "Mid-level"

    words = re.findall(r'\b[a-z]{3,}\b', text.lower())
    keywords = list(set(words))[:10]

    return JDOutput(
        required_skills=skills,
        tools=tools,
        soft_skills=soft,
        experience_level=level,
        keywords=keywords
    )


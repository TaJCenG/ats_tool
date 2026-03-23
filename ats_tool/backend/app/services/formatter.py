from typing import List, Dict, Any
from ..schemas import OptimizedOutput

def format_resume(optimized: OptimizedOutput) -> str:
    lines = []
    lines.append("ATS OPTIMIZED RESUME")
    lines.append("=" * 40)
    lines.append("")

    lines.append("SKILLS")
    lines.append("-" * 20)
    for skill in optimized.optimized_skills:
        lines.append(f"• {skill}")
    lines.append("")

    lines.append("EXPERIENCE")
    lines.append("-" * 20)
    for exp in optimized.optimized_experience:
        lines.append(f"Role: {exp['role']}")
        lines.append(f"Technologies: {', '.join(exp['technologies'])}")
        for bullet in exp['bullets']:
            lines.append(f"  • {bullet}")
        lines.append("")

    lines.append("PROJECTS")
    lines.append("-" * 20)
    for proj in optimized.optimized_projects:
        lines.append(f"• {proj}")
    lines.append("")

    return "\n".join(lines)
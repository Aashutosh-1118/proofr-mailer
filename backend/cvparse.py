"""Turn a CV (PDF or text) into a small profile dict. Rule based, no API needed."""
import re
from pathlib import Path

SKILLS = [
    "python", "sql", "fastapi", "react", "c++", "java", "javascript", "typescript",
    "node", "django", "flask", "scikit-learn", "xgboost", "pytorch", "tensorflow",
    "langchain", "chromadb", "streamlit", "docker", "aws", "git", "pandas", "numpy",
    "machine learning", "nlp", "rag", "llm", "data analysis", "tableau", "power bi",
    "postgresql", "mongodb", "html", "css", "next.js",
]

EDU_WORDS = r"(university|institute|college|nit |iit |iiit|school of)"
SECTION_HEADS = {
    "experience": r"^(work )?(experience|internships?)\b",
    "education": r"^education\b",
    "interests": r"^(interests|hobbies)\b",
    "projects": r"^projects?\b",
    "skills": r"^(technical )?skills\b",
}


def read_text(path: str) -> str:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        import pdfplumber
        with pdfplumber.open(p) as pdf:
            return "\n".join((page.extract_text() or "") for page in pdf.pages)
    return p.read_text(errors="ignore")


def split_sections(text: str) -> dict:
    sections, current = {}, "header"
    for line in text.splitlines():
        clean = line.strip()
        if not clean:
            continue
        matched = None
        for name, pat in SECTION_HEADS.items():
            if re.match(pat, clean, re.I) and len(clean) < 40:
                matched = name
                break
        if matched:
            current = matched
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(clean)
    return sections


def parse_cv(text: str) -> dict:
    low = text.lower()
    sections = split_sections(text)

    skills = sorted({s for s in SKILLS if re.search(r"(?<![a-z])" + re.escape(s) + r"(?![a-z])", low)})

    education = [l for l in sections.get("education", []) if re.search(EDU_WORDS, l, re.I)]
    college = education[0] if education else ""

    companies = []
    for l in sections.get("experience", []):
        # lines like "Software Intern, Acme Corp" or "Acme Corp | Intern"
        if len(l) < 80 and not l.startswith(("-", "•")) and not re.search(r"\d{4}", l):
            companies.append(l)
    interests = []
    for l in sections.get("interests", []):
        interests += [x.strip() for x in re.split(r"[,|;•]", l) if x.strip()]

    name = sections.get("header", [""])[0] if sections.get("header") else ""
    return {
        "name": name,
        "college": college,
        "past_companies": companies[:6],
        "skills": skills,
        "interests": interests[:10],
    }

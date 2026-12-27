"""Turns a PDF CV into a structured profile. English, text-based PDFs only."""
import re
from datetime import date

import pymupdf

from .skills import extract_skills

HEADINGS = {
    "education": r"education|academic background",
    "experience": r"(work |professional )?experience|employment( history)?|internships?",
    "projects": r"(academic |personal )?projects",
    "certifications": r"certifications?|certificates|courses",
    "skills": r"(technical |soft )?skills",
    "summary": r"summary|profile|objective|about me",
}
LEVELS = [
    (4, r"ph\.?\s?d|doctorate"),
    (3, r"master|m\.sc|msc\b|mba\b"),
    (2, r"bachelor|b\.sc|bsc\b|undergraduate|faculty of"),
    (1, r"diploma|associate degree"),
]
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
DATE = r"(?:(?P<m{0}>jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+|(?P<n{0}>\d{{1,2}})/)?(?P<y{0}>(?:19|20)\d\d)"
RANGE = re.compile(DATE.format(1) + r"\s*(?:-|–|—|to)\s*(?:" + DATE.format(2) + r"|(?P<now>present|current|now))", re.I)


def pdf_to_text(data: bytes) -> str:
    try:
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            text = "\n".join(page.get_text() for page in doc)
    except Exception as exc:
        raise ValueError("This file could not be read as a PDF.") from exc
    if len(text.strip()) < 30:
        raise ValueError("No text found. Scanned (image-only) CVs are not supported.")
    return text


def split_sections(text: str) -> dict[str, str]:
    sections, current = {}, "header"
    for line in text.splitlines():
        title = line.strip().rstrip(":").strip().lower()
        match = next((k for k, p in HEADINGS.items() if re.fullmatch(p, title)), None)
        if match:
            current = match
        elif line.strip():
            sections[current] = sections.get(current, "") + line.strip() + "\n"
    return sections


def years_of_experience(text: str, today: date | None = None) -> float:
    """Merges overlapping date ranges; also honours statements like '3 years of experience'."""
    today = today or date.today()

    def index(m, i):
        month = m[f"m{i}"]
        number = MONTHS.index(month.lower()) + 1 if month else int(m[f"n{i}"] or 1)
        return int(m[f"y{i}"]) * 12 + min(max(number, 1), 12) - 1

    spans = []
    for m in RANGE.finditer(text):
        start = index(m, 1)
        end = today.year * 12 + today.month - 1 if m["now"] else index(m, 2)
        if end > start:
            spans.append((start, end))
    months, last_end = 0, 0
    for start, end in sorted(spans):
        months += max(0, end - max(start, last_end))
        last_end = max(last_end, end)
    return round(months / 12, 1)


def education_level(text: str) -> int:
    return next((level for level, p in LEVELS if re.search(p, text, re.I)), 0)


def build_profile(text: str) -> dict:
    sections = split_sections(text)
    lines = lambda key: [l for l in sections.get(key, "").splitlines() if l]
    stated = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\+?\s*years?(?: of)?(?: \w+){0,2} experience", text, re.I)]
    header = [l for l in text.splitlines() if l.strip()]
    return {
        "name": header[0].strip()[:80] if header else "Unknown",
        "skills": extract_skills(text),
        "education": lines("education"),
        "experience": lines("experience"),
        "projects": lines("projects"),
        "certifications": lines("certifications"),
        "education_level": education_level(sections.get("education", text)),
        "years_experience": max([years_of_experience(sections.get("experience", ""))] + stated),
        "text": text,
    }

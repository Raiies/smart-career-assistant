from datetime import date

import pymupdf
from fastapi.testclient import TestClient

from app.parser import years_of_experience
from app.skills import extract_skills

CV = """Sara Test
Education
Bachelor of Computer Science
Experience
Data intern, Jan 2025 - Jan 2026
Skills
Python, SQL, Pandas, Git, C++
"""


def make_pdf(text):
    doc = pymupdf.open()
    doc.new_page().insert_text((72, 72), text)
    return doc.tobytes()


def test_skills_use_word_boundaries():
    assert extract_skills("JavaScript and C++") == ["JavaScript", "C++"]
    assert extract_skills("digital reaction") == []


def test_overlapping_jobs_counted_once():
    text = "Jan 2020 - Jan 2022\nJan 2021 - Jan 2023"
    assert years_of_experience(text, date(2026, 1, 1)) == 3.0


def test_full_flow(tmp_path, monkeypatch):
    monkeypatch.setenv("SCA_DB", str(tmp_path / "t.db"))
    monkeypatch.setenv("SCA_USE_TFIDF", "1")
    from app.api import app
    with TestClient(app) as client:
        profile = client.post("/candidates", files={"file": ("cv.pdf", make_pdf(CV))}).json()
        assert profile["years_experience"] == 1.0 and profile["education_level"] == 2
        url = f"/candidates/{profile['id']}"
        jobs = client.get(url + "/matches").json()["jobs"]
        assert jobs == sorted(jobs, key=lambda j: -j["score"])
        job = next(j for j in jobs if j["missing"])
        assert client.get(f"{url}/jobs/{job['id']}/roadmap").json()[0]["skill"] == job["missing"][0]
        client.put(url + "/learned", json={"skills": job["missing"]})
        after = next(j for j in client.get(url + "/matches").json()["jobs"] if j["id"] == job["id"])
        assert after["score"] > job["score"] and not after["missing"]
        assert client.post("/candidates", files={"file": ("x.pdf", b"nope")}).status_code == 422
        assert client.delete(url).status_code == 200
        assert client.get(url + "/matches").status_code == 404

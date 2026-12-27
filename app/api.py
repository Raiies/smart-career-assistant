from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel, Field

from . import database as db
from .matcher import method, rank_jobs, roadmap
from .parser import build_profile, pdf_to_text

MAX_BYTES = 5 * 1024 * 1024


@asynccontextmanager
async def lifespan(_):
    db.init()
    yield


app = FastAPI(title="Smart Career Assistant", lifespan=lifespan)


class Job(BaseModel):
    title: str = Field(min_length=2)
    company: str = ""
    description: str = Field(min_length=10)
    skills: str = Field(min_length=1)
    min_years: float = Field(0, ge=0)
    education_level: int = Field(0, ge=0, le=4)


class Learned(BaseModel):
    skills: list[str]


def candidate_or_404(cid: int):
    found = db.get_candidate(cid)
    if not found:
        raise HTTPException(404, "Candidate not found.")
    return found


def public(cid: int, profile: dict, learned: list[str]) -> dict:
    return {"id": cid, "learned": learned, **{k: v for k, v in profile.items() if k != "text"}}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/candidates")
def upload_cv(file: UploadFile):
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "The CV must be smaller than 5 MB.")
    try:
        profile = build_profile(pdf_to_text(data))
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    return public(db.save_candidate(profile), profile, [])


@app.get("/candidates/{cid}/matches")
def matches(cid: int):
    profile, learned = candidate_or_404(cid)
    return {"method": method(), "jobs": rank_jobs(profile, db.list_jobs(), learned)}


@app.get("/candidates/{cid}/jobs/{job_id}/roadmap")
def job_roadmap(cid: int, job_id: int):
    profile, learned = candidate_or_404(cid)
    job = next((j for j in db.list_jobs() if j["id"] == job_id), None)
    if not job:
        raise HTTPException(404, "Job not found.")
    return roadmap(rank_jobs(profile, [job], learned)[0]["missing"])


@app.put("/candidates/{cid}/learned")
def update_learned(cid: int, body: Learned):
    candidate_or_404(cid)
    db.set_learned(cid, body.skills)
    return {"learned": body.skills}


@app.delete("/candidates/{cid}")
def delete(cid: int):
    candidate_or_404(cid)
    db.delete_candidate(cid)
    return {"deleted": cid}


@app.get("/jobs")
def jobs():
    return db.list_jobs()


@app.post("/jobs", status_code=201)
def create_job(job: Job):
    return {"id": db.add_job(job.model_dump())}

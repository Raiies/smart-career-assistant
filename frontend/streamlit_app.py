import os

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

API = os.getenv("SCA_API", "http://127.0.0.1:8000")
st.set_page_config(page_title="Smart Career Assistant", page_icon="🎯", layout="wide")


def call(method, path, **kwargs):
    try:
        r = requests.request(method, API + path, timeout=300, **kwargs)
    except requests.ConnectionError:
        st.error("The backend is not running. Start it with: uvicorn app.api:app")
        st.stop()
    if not r.ok:
        try:
            st.error(r.json().get("detail", r.text))
        except ValueError:
            st.error(r.text)
        st.stop()
    return r.json()


st.title("🎯 Smart Career Assistant")

with st.sidebar:
    st.header("Your CV")
    upload = st.file_uploader("Upload a PDF", type="pdf")
    if upload and st.button("Analyze CV", type="primary", use_container_width=True):
        with st.spinner("Reading your CV..."):
            st.session_state.profile = call("post", "/candidates", files={"file": (upload.name, upload.getvalue())})
    if "profile" in st.session_state and st.button("Delete my data", use_container_width=True):
        call("delete", f"/candidates/{st.session_state.profile['id']}")
        del st.session_state.profile
        st.rerun()

profile = st.session_state.get("profile")
tabs = st.tabs(["Profile", "Job matches", "Skill gaps & roadmap", "Add a job"])

with tabs[3]:
    with st.form("job", clear_on_submit=True):
        title = st.text_input("Job title")
        company = st.text_input("Company")
        description = st.text_area("Description")
        skills = st.text_input("Required skills (comma separated)")
        years = st.number_input("Minimum years of experience", 0.0, 30.0, 0.0)
        level = st.selectbox("Minimum education", range(5), index=2,
                             format_func=["None", "Diploma", "Bachelor's", "Master's", "PhD"].__getitem__)
        if st.form_submit_button("Add job"):
            call("post", "/jobs", json=dict(title=title, company=company, description=description,
                                            skills=skills, min_years=years, education_level=level))
            st.success("Job added. Only skills in the skill catalogue count toward the score.")

if not profile:
    with tabs[0]:
        st.info("Upload your CV in the sidebar to begin.")
    st.stop()

result = call("get", f"/candidates/{profile['id']}/matches")
jobs = result["jobs"]

with tabs[0]:
    st.subheader(profile["name"])
    a, b, c = st.columns(3)
    a.metric("Skills found", len(profile["skills"]))
    b.metric("Years of experience", profile["years_experience"])
    c.metric("Best match", f"{jobs[0]['score']}%" if jobs else "-")
    st.write("**Skills:** " + (", ".join(profile["skills"]) or "none recognised"))
    for key in ("education", "experience", "projects", "certifications"):
        if profile[key]:
            with st.expander(key.title()):
                st.text("\n".join(profile[key]))

with tabs[1]:
    st.caption(f"Matching method: {result['method']}")
    if jobs:
        frame = pd.DataFrame([{"Job": f"{j['title']} ({j['company']}) #{j['id']}", "Score": j["score"]} for j in jobs[:10]])
        fig = px.bar(frame, x="Score", y="Job", orientation="h", range_x=[0, 100])
        fig.update_yaxes(autorange="reversed", title=None)
        st.plotly_chart(fig, use_container_width=True)
    for j in jobs[:10]:
        with st.expander(f"{j['score']}% · {j['title']} · {j['company']}"):
            st.write(j["description"])
            st.write(f"**Required skills:** {j['skills']}")
            left, right = st.columns(2)
            left.markdown("**Strengths**\n" + "".join(f"\n- {s}" for s in j["strengths"]))
            right.markdown("**Weaknesses**\n" + "".join(f"\n- {s}" for s in j["weaknesses"]))
            st.caption("Score breakdown: " + ", ".join(f"{k} {v}%" for k, v in j["breakdown"].items()))

with tabs[2]:
    if not jobs:
        st.info("No jobs yet.")
        st.stop()
    by_id = {j["id"]: j for j in jobs}
    job_id = st.selectbox("Target job", list(by_id), format_func=lambda i: f"{by_id[i]['title']} · {by_id[i]['company']}")
    job = by_id[job_id]
    required = job["matched"] + job["missing"]
    if required:
        st.progress(len(job["matched"]) / len(required), text=f"Skill compatibility: {job['breakdown']['skills']}%")
    steps = call("get", f"/candidates/{profile['id']}/jobs/{job_id}/roadmap")
    if not steps:
        st.success("You have all the listed skills for this job.")
    for s in steps:
        st.markdown(f"**{s['step']}. {s['skill']}** · [learning resource]({s['resource']})  \nProject: {s['project']}")
    st.divider()
    options = sorted(set(job["missing"]) | set(profile["learned"]))
    learned = st.multiselect("Skills you have learned since uploading", options, default=profile["learned"],
                             key=f"learned-{job_id}")
    if st.button("Save progress"):
        profile["learned"] = call("put", f"/candidates/{profile['id']}/learned", json={"skills": learned})["learned"]
        st.rerun()

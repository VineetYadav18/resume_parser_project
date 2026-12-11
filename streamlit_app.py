"""Recruitment Copilot - Streamlit frontend (3 logins + Milestone 1-3 screens).
Run:  streamlit run streamlit_app.py
"""
import os
import tempfile

import streamlit as st

try:
    import interview_assistant as ia
except Exception:
    ia = None

st.set_page_config(page_title="Recruitment Copilot", page_icon="🧑‍💼", layout="wide")

CSS = """
<style>
html, body, [class*="css"] {font-family:'Inter',system-ui,sans-serif;}
.stApp {background:#f3f4f6;}
#MainMenu, footer, header {visibility:hidden;}
section[data-testid="stSidebar"] {background:#fff;border-right:1px solid #e5e7eb;}
.logo{display:flex;align-items:center;gap:10px;font-weight:600;margin:4px 0 18px;color:#111827}
.lg{width:34px;height:34px;border-radius:8px;background:linear-gradient(135deg,#2563eb,#dc2626);color:#fff;font-weight:700;font-size:12px;display:grid;place-items:center}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:16px;margin-bottom:14px;color:#111827}
.card h3{font-size:14px;font-weight:600;margin:0 0 12px}
.sub{color:#6b7280;font-size:13px}
.badge{background:#2563eb;color:#fff;padding:6px 12px;border-radius:6px;font-size:12px;font-weight:600;float:right}
.badge.g{background:#22c55e}.badge.o{background:#f59e0b}
.tag{display:inline-block;background:#dbeafe;color:#1d4ed8;border-radius:4px;padding:2px 8px;font-size:11px;margin:2px 3px 2px 0}
.stat{border:1px solid #e5e7eb;border-radius:8px;text-align:center;padding:8px;display:inline-block;width:31%;margin-right:1.5%;vertical-align:top}
.stat small{color:#6b7280;font-size:11px;display:block}.stat b{font-size:20px}
.bar{height:6px;background:#e5e7eb;border-radius:4px;overflow:hidden}.bar i{display:block;height:100%}
.kv{display:grid;grid-template-columns:1fr 1fr;gap:6px 10px;font-size:12px}.kv span{color:#6b7280}
.cand{display:flex;justify-content:space-between;align-items:center;padding:12px 0;border-bottom:1px solid #e5e7eb}
.ring{width:46px;height:46px;border-radius:50%;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:700;font-size:13px}
.ring small{font-size:8px;font-weight:500}
.sk{margin-bottom:14px;font-size:12px}.sk div.h{display:flex;justify-content:space-between;margin-bottom:5px}
.rec{background:#dbeafe;color:#1d4ed8;border-radius:8px;padding:12px;font-size:12px}
.q{display:flex;gap:10px;padding:10px 0;font-size:13px}.q i{background:#2563eb;color:#fff;border-radius:50%;min-width:20px;height:20px;font-size:11px;font-style:normal;display:grid;place-items:center}
.q small{color:#6b7280;display:block;margin-top:3px}
.chat{background:#f9fafb;border-radius:8px;padding:12px;display:flex;flex-direction:column;gap:10px}
.m{max-width:85%;padding:10px 12px;border-radius:8px;font-size:12.5px;background:#fff;border:1px solid #e5e7eb}
.m.u{align-self:flex-end;background:#dbeafe;color:#1d4ed8;border-color:transparent}
.ats{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}
.ats div{border:1px solid #e5e7eb;border-radius:8px;padding:8px;font-size:12px}
.kp b{display:block;font-size:26px;margin:4px 0}.up{color:#22c55e;font-size:12px}
.pill{background:#dcfce7;color:#15803d;border-radius:4px;padding:2px 8px;font-size:11px}
.stButton>button{background:#2563eb;color:#fff;border:0;border-radius:6px;font-weight:600}
.stButton>button:hover{background:#1d4ed8;color:#fff}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

ROLES = {
    "candidate": dict(label="Candidate", title="Candidate sign in", desc="Upload your resume and attend AI screening.",
                      nav=["Dashboard", "Resume Upload", "Interview Assistant", "Settings"]),
    "recruiter": dict(label="Recruiter", title="Recruiter sign in", desc="Rank candidates, review skill gaps and run interviews.",
                      nav=["Dashboard", "Resume Upload", "Candidates", "Job Postings", "Interview Assistant", "Settings"]),
    "admin": dict(label="Admin", title="Admin sign in", desc="View hiring analytics, approve candidates and manage reports.",
                  nav=["Dashboard", "Candidates", "Job Postings", "Interview Assistant", "Settings"]),
}
ICON = {"Dashboard": "▦", "Resume Upload": "📄", "Candidates": "👥", "Job Postings": "💼",
        "Analytics": "📊", "Interview Assistant": "💬", "Settings": "⚙"}

CANDS = {
    "Sarah Johnson": dict(m=92, tags=["Python", "TensorFlow", "ML", "NLP"],
        gaps=[("TensorFlow", "Advanced", "Required", 90, "#22c55e"), ("Kubernetes", "Intermediate", "Required", 55, "#f59e0b"),
              ("MLOps", "Basic", "Preferred", 30, "#ef4444"), ("AWS SageMaker", "None", "Required", 0, "#ef4444")],
        rec="Sarah shows strong ML fundamentals but needs development in deployment technologies. Consider AWS SageMaker certification and Kubernetes training to bridge gaps. Estimated learning time: 3-4 weeks."),
    "Michael Chen": dict(m=78, tags=["PyTorch", "Computer Vision", "Deep Learning"],
        gaps=[("TensorFlow", "Intermediate", "Required", 55, "#f59e0b"), ("Kubernetes", "Basic", "Required", 30, "#ef4444"),
              ("MLOps", "Intermediate", "Preferred", 55, "#f59e0b"), ("AWS SageMaker", "Basic", "Required", 25, "#ef4444")],
        rec="Michael has excellent deep learning depth. Focus on TensorFlow and Kubernetes for production work. Estimated learning time: 5-6 weeks."),
    "Emily Rodriguez": dict(m=85, tags=["R", "Statistics", "Data Viz"],
        gaps=[("TensorFlow", "Basic", "Required", 30, "#ef4444"), ("Kubernetes", "None", "Required", 0, "#ef4444"),
              ("MLOps", "Basic", "Preferred", 30, "#f59e0b"), ("AWS SageMaker", "Intermediate", "Required", 55, "#f59e0b")],
        rec="Emily has strong statistical foundations. Build engineering skills in TensorFlow and containerization. Estimated learning time: 6-8 weeks."),
}

S = st.session_state
S.setdefault("user", None)
S.setdefault("page", None)
S.setdefault("processed", 247)
S.setdefault("profiles", 235)
S.setdefault("parsed", dict(name="Sarah Johnson", email="sarah@example.com", phone="(555) 123-4567",
                            experience="5 years", education="MS Computer Science", location="San Francisco, CA",
                            skills=["Python", "Machine Learning", "Data Analysis", "TensorFlow", "SQL", "Project Management"],
                            file="Sarah_Johnson_Resume.pdf", size="1.2 MB"))
S.setdefault("recent", [("Sarah Johnson", "sarah@example.com", "5 years", ["Python", "ML", "SQL"]),
                        ("Michael Chen", "michael@example.com", "8 years", ["JavaScript", "React", "Node.js"])])
S.setdefault("chat", [("a", "Hello Sarah, I'm your AI interviewer today. Let's start with a technical question about your experience with machine learning deployment."),
                      ("u", "I'd be happy to discuss my experience with ML deployment."),
                      ("a", "Great! Can you describe your approach to monitoring machine learning models in production and how you handle model drift?")])


def tags(items):
    return "".join(f'<span class="tag">{t}</span>' for t in items)


S.setdefault("ukey", 0)
S.setdefault("last_file", None)
S.setdefault("last_parsed", None)
import json


def load_cands():
    try:
        with open("candidates.json", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return []


def persist():
    try:
        with open("candidates.json", "w", encoding="utf-8") as fh:
            json.dump(S.cands, fh, ensure_ascii=False)
    except Exception:
        pass


S.setdefault("cands", load_cands())


def load_jobs():
    try:
        with open("jobs.json", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return []


def persist_jobs():
    try:
        with open("jobs.json", "w", encoding="utf-8") as fh:
            json.dump(S.jobs, fh, ensure_ascii=False)
    except Exception:
        pass


S.setdefault("jobs", load_jobs())
S.setdefault("ats", ia.ats_load() if ia else {})
S.setdefault("interview", None)


def db_save(c):
    try:
        from database.db import SessionLocal
        from database.models import Candidate
        with SessionLocal() as db:
            db.add(Candidate(name=c["name"], email=c["email"], phone=c["phone"], skills=", ".join(c["skills"]),
                             education=", ".join(c["education"]), experience_years=c["experience"]))
            db.commit()
    except Exception:
        pass


def db_delete(email):
    try:
        from database.db import SessionLocal
        from database.models import Candidate
        with SessionLocal() as db:
            db.query(Candidate).filter(Candidate.email == email).delete()
            db.commit()
    except Exception:
        pass


def fields_found(c):
    good = lambda v: bool(v) and v not in ("-", "Not found")
    return sum([good(c["name"]), good(c["email"]), good(c["phone"]),
                c["experience"] > 0, bool(c["education"]), bool(c["skills"])])


def delete_candidate(i):
    c = S.cands.pop(i)
    persist()
    db_delete(c["email"])
    lp = S.last_parsed
    if lp and lp["email"] == c["email"] and lp["name"] == c["name"]:
        S.last_parsed = None
        S.last_file = None
        S.ukey += 1


def dashboard_block():
    cs = S.cands
    n = len(cs)
    pct = round(100 * sum(fields_found(c) for c in cs) / (6 * n)) if n else 0
    complete = sum(1 for c in cs if fields_found(c) == 6)
    uniq = len({sk.lower() for c in cs for sk in c["skills"]})
    cards = [("📄", "Resumes Processed", n), ("％", "Fields Found", f"{pct}%"),
             ("✔", "Complete Profiles", complete), ("✨", "Unique Skills Found", uniq)]
    ico = "width:44px;height:44px;border-radius:10px;background:#dbeafe;color:#2563eb;display:grid;place-items:center;font-size:18px"
    for col, (ic, lab, val) in zip(st.columns(4), cards):
        col.markdown(f'<div class="card" style="display:flex;gap:14px;align-items:center"><div style="{ico}">{ic}</div>'
                     f'<div><span class="sub">{lab}</span><br><b style="font-size:28px">{val}</b></div></div>', unsafe_allow_html=True)
    st.markdown('<div class="card" style="margin-bottom:0"><h3 style="font-size:16px;margin:0">Recent Candidates</h3></div>', unsafe_allow_html=True)
    if not cs:
        st.info("No candidates yet. Upload a resume below.")
        return
    widths = [2, 3, 1.5, 2, 4, 1.5, 0.8]
    for col, t in zip(st.columns(widths), ["Candidate Name", "Email", "Experience", "Phone", "Key Skills", "Status", ""]):
        col.markdown(f'<span class="sub"><b>{t}</b></span>', unsafe_allow_html=True)
    for i, c in enumerate(list(cs)):
        c1, c2, c3, cp, c4, c5, c6 = st.columns(widths)
        c1.write(c["name"])
        c2.write(c["email"])
        cp.write(c.get("phone") or "-")
        c3.write(f'{c["experience"]} years' if c["experience"] else "-")
        extra = len(c["skills"]) - 3
        more = f'<span class="tag" style="background:#f3f4f6;color:#6b7280">+{extra}</span>' if extra > 0 else ""
        c4.markdown(tags(c["skills"][:3]) + more, unsafe_allow_html=True)
        c5.markdown('<span class="pill">Processed</span>', unsafe_allow_html=True)
        if c6.button("🗑", key=f"del_{i}_{c['email']}", help="Delete this candidate"):
            delete_candidate(i)
            st.rerun()


def head(title, sub, badge=None, cls=""):
    b = f'<span class="badge {cls}">{badge}</span>' if badge else ""
    st.markdown(f'{b}<h2 style="margin:0;font-size:22px;color:#111827">{title}</h2><p class="sub">{sub}</p>', unsafe_allow_html=True)


# ---------------------------------------------------------------- login pages
def login_page():
    role = st.query_params.get("login", "candidate")
    if role not in ROLES:
        role = "candidate"
    r = ROLES[role]
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        st.markdown(f'<div class="card"><div class="logo"><div class="lg">RC</div>Recruitment Copilot</div>'
                    f'<h2 style="margin:0;font-size:22px">{r["title"]}</h2><p class="sub">{r["desc"]}</p></div>', unsafe_allow_html=True)
        email = st.text_input("Email", key=f"em_{role}", placeholder="you@company.com")
        pw = st.text_input("Password", key=f"pw_{role}", type="password")
        if st.button("Sign in", use_container_width=True, key=f"go_{role}"):
            if email and pw:
                S.user = dict(role=role, email=email)
                S.page = r["nav"][0]
                st.rerun()
            else:
                st.error("Enter your email and password to sign in.")
        st.caption("Demo: any email and password works.")
        cols = st.columns(2)
        for c, k in zip(cols, [k for k in ROLES if k != role]):
            if c.button(f"{ROLES[k]['label']} login", key=f"sw_{k}", use_container_width=True):
                st.query_params["login"] = k
                st.rerun()


# ---------------------------------------------------------------- pages
def page_dashboard():
    head("Dashboard", "Overview of your resume parsing activity", "Milestone 1")
    dashboard_block()


def page_upload():
    head("Resume Parsing & Candidate Profiling", "Overview, upload and process resumes to create structured candidate profiles", "Milestone 1")
    left, right = st.columns([1.15, 1])
    with left:
        st.markdown('<div class="card"><h3>📄 Upload Resume</h3><p class="sub">Supported formats: PDF, DOCX</p></div>', unsafe_allow_html=True)
        up = st.file_uploader("Drag and drop resumes or click to browse", type=["pdf", "docx"],
                              label_visibility="collapsed", key=f"up_{S.ukey}")
        if up is not None and S.last_file != (up.name, up.size):
            from parser.resume_parser import parse_resume
            suffix = os.path.splitext(up.name)[1]
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(up.getbuffer())
            ok = False
            try:
                c = parse_resume(tmp.name)
                cand = dict(name=c["name"] or "Not found", email=c["email"] or "-", phone=c["phone"] or "-",
                            experience=c["experience_years"], education=c["education"], skills=c["skills"])
                S.cands.insert(0, cand)
                S.last_parsed = dict(cand, file=up.name, size=f"{up.size / 1024:.0f} KB")
                S.last_file = (up.name, up.size)
                db_save(cand)
                persist()
                ok = True
            except Exception as e:
                st.error(f"Could not parse resume: {e}")
            finally:
                os.unlink(tmp.name)
            if ok:
                st.rerun()
        lp = S.last_parsed
        if lp:
            st.markdown(f'<div class="card" style="background:#dbeafe"><b>{lp["file"]}</b>'
                        f'<div class="sub" style="font-size:11px">Uploaded just now · {lp["size"]}</div></div>', unsafe_allow_html=True)
            if st.button("🗑 Remove this resume", key="rm_current"):
                for i, c in enumerate(S.cands):
                    if c["email"] == lp["email"] and c["name"] == lp["name"]:
                        delete_candidate(i)
                        break
                else:
                    S.last_parsed = None
                    S.last_file = None
                    S.ukey += 1
                st.rerun()
        else:
            st.caption("No resume uploaded yet.")
    with right:
        p = S.last_parsed or dict(name="-", email="-", phone="-", experience=0, education=[], skills=[])
        pct = round(100 * fields_found(p) / 6)
        exp = f'{p["experience"]} years' if p["experience"] else "-"
        st.markdown(f"""<div class="card"><h3>📊 Extracted Information</h3>
        <div style="display:flex;justify-content:space-between;font-size:12px"><span>Fields found</span><b style="color:#22c55e">{pct}%</b></div>
        <div class="bar"><i style="width:{pct}%;background:#22c55e"></i></div><br>
        <div class="kv"><div><span>Name:</span> {p["name"]}</div><div><span>Email:</span> {p["email"]}</div>
        <div><span>Phone:</span> {p["phone"]}</div><div><span>Experience:</span> {exp}</div>
        <div><span>Education:</span> {", ".join(p["education"]) or "-"}</div></div>
        <div style="margin-top:8px"><span class="sub">Skills:</span><br>{tags(p["skills"])}</div></div>""", unsafe_allow_html=True)


JOB_PRESETS = {
    "Senior ML Engineer": "Looking for a Senior Machine Learning Engineer.\n\nRequirements:\nPython\nMachine Learning\nDeep Learning\nTensorFlow\nKubernetes\nAWS\n\nExperience: 5 years",
    "Data Scientist": "Looking for a Data Scientist.\n\nRequirements:\nPython\nMachine Learning\nSQL\nAWS\nTensorFlow\n\nExperience: 3 years",
    "Data Analyst": "Looking for a Data Analyst.\n\nRequirements:\nSQL\nExcel\nPower BI\nTableau\n\nExperience: 2 years",
    "Custom job description": "",
}


def page_candidates():
    import html as _h
    head("Matching & Skill Analysis", "Candidate-job matching and skill-gap analysis", "Milestone 2", "g")
    try:
        from matching_engine import parse_job, rank_candidates
    except Exception as e:
        st.error(f"Matching engine could not be loaded: {e}")
        return

    st.markdown('<div class="card"><h3>📝 Job Description</h3></div>', unsafe_allow_html=True)
    import zlib
    jobs = {j["title"]: j["description"] for j in S.jobs}
    for k, v in JOB_PRESETS.items():
        jobs.setdefault(k, v)
    if S.get("job_choice") not in jobs:
        S.pop("job_choice", None)
    choice = st.selectbox("Job Position", list(jobs), key="job_choice")
    jd = st.text_area("Job description (edit it or paste your own)", value=jobs[choice], height=170,
                      key=f"jd_{choice}_{zlib.crc32(jobs[choice].encode('utf-8'))}")
    if not jd.strip():
        st.info("Paste a job description to start matching.")
        return
    job = parse_job(jd, choice if choice != "Custom job description" else "Custom role")
    if not job["skills"]:
        st.warning("No known skills found in this job description. Add skills such as Python, SQL or AWS.")
        return
    exp_txt = f'{job["experience_years"]} years' if job["experience_years"] else "not specified"
    st.markdown(f'<div class="card"><h3>🎯 Required skills (detected)</h3>{tags(_h.escape(s) for s in job["skills"])}'
                f'<div class="sub" style="margin-top:8px">Experience: {exp_txt}</div></div>', unsafe_allow_html=True)

    if not S.cands:
        st.info("No candidates yet. Upload resumes in Resume Upload first, then come back here.")
        return
    ranked = rank_candidates(S.cands, job)

    left, right = st.columns(2)
    with left:
        st.markdown('<div class="card"><h3>👥 Candidate Matching (ranked)</h3></div>', unsafe_allow_html=True)
        for r in ranked:
            sc = r["Match Score"]
            color = "#22c55e" if sc >= 75 else "#f59e0b" if sc >= 55 else "#ef4444"
            st.markdown(f'<div class="card cand"><div><b>{r["Rank"]}. {_h.escape(str(r["Candidate"]))}</b><br>'
                        f'{tags(_h.escape(s) for s in r["Matched Skills"][:4])}'
                        f'<div class="sub">{r["Verdict"]}</div></div>'
                        f'<div class="ring" style="background:{color}">{sc:.0f}%<small>Match</small></div></div>', unsafe_allow_html=True)
    with right:
        i = st.selectbox("Candidate", list(range(len(ranked))), key="gap_who",
                         format_func=lambda k: f'{ranked[k]["Rank"]}. {ranked[k]["Candidate"]}')
        r = ranked[i]
        bars = ""
        for s in job["skills"]:
            ok = s in r["Matched Skills"]
            bars += (f'<div class="sk"><div class="h"><b>{_h.escape(s)}</b>'
                     f'<span style="color:{"#22c55e" if ok else "#ef4444"}">{"Matched" if ok else "Missing"}</span></div>'
                     f'<div class="bar"><i style="width:{100 if ok else 0}%;background:#22c55e"></i></div></div>')
        if r["Missing Skills"]:
            rec = "<br>".join(f"{_h.escape(s)}: {_h.escape(c)}" for s, c in r["Recommendations"].items())
        else:
            rec = "No skill gaps - all required skills are matched."
        scores = (f'<div class="kv"><div><span>Skill match:</span> {r["Skill Score"]:.0f}%</div>'
                  f'<div><span>Semantic match:</span> {r["Semantic Score"]:.0f}%</div>'
                  f'<div><span>Experience:</span> {r["Experience Score"]:.0f}%</div>'
                  f'<div><span>Education:</span> {r["Education Score"]:.0f}%</div></div><br>')
        st.markdown(f'<div class="card"><h3>📈 Skill Gap Analysis - {_h.escape(str(r["Candidate"]))}</h3>{scores}{bars}'
                    f'<div class="rec"><b>Recommendations</b><br>{rec}</div></div>', unsafe_allow_html=True)

    with st.expander("📋 Skill gap report - all candidates"):
        st.table({"Rank": [x["Rank"] for x in ranked],
                  "Candidate": [x["Candidate"] for x in ranked],
                  "Match Score": [f'{x["Match Score"]:.0f}%' for x in ranked],
                  "Missing Skills": [", ".join(x["Missing Skills"]) or "None" for x in ranked],
                  "Verdict": [x["Verdict"] for x in ranked]})


def _job_options():
    opts = {}
    for j in S.jobs:
        opts[j["title"]] = dict(skills=j.get("skills", []), experience=j.get("experience", 0), role=None)
    for k, v in ia.ROLE_PRESETS.items():
        opts.setdefault(k, dict(skills=v["skills"], experience=v["experience"], role=k))
    return opts


def _ats_event(event, rec):
    url = (S.get("ats_hook") or "").strip()
    if url:
        ia.push_webhook(url, {"event": event, "candidate": rec})


def _tab_questions(opts):
    import html as _h
    c1, c2 = st.columns(2)
    job = c1.selectbox("Job Position", list(opts), key="iq_job")
    types = c2.multiselect("Question Type", list(ia.TYPES), default=list(ia.TYPES), key="iq_types")
    n = st.slider("Number of questions", 4, 15, 8, key="iq_n")
    if st.button("🔄 Generate new questions", key="iq_gen"):
        S.iq_seed = (S.get("iq_seed") or 0) + 1
    if not types:
        st.info("Choose at least one question type.")
        return
    o = opts[job]
    qs = ia.generate_questions(o["skills"], o["role"], o["experience"], n, tuple(types), seed=S.get("iq_seed") or 0)
    items = "".join(f'<div class="q"><i>{i + 1}</i><div>{_h.escape(q["question"])}'
                    f'<small>{q["category"]} • {_h.escape(q["skill"])} • {q["difficulty"]} • {q["minutes"]}</small></div></div>'
                    for i, q in enumerate(qs))
    st.markdown(f'<div class="card"><h3>📋 Interview Questions - {_h.escape(job)}</h3>{items}</div>', unsafe_allow_html=True)
    st.download_button("⬇ Download these questions (.txt)", ia.questions_to_text(job, qs),
                       file_name="interview_questions.txt", key="iq_dl")
    with st.expander("📚 Questions for all job roles"):
        allq = ia.generate_for_all_roles(6, S.get("iq_seed") or 0)
        st.table({"Role": list(allq),
                  "Questions": [len(v) for v in allq.values()],
                  "Technical": [sum(q["category"] == "Technical" for q in v) for v in allq.values()],
                  "Scenario": [sum(q["category"] == "Scenario" for q in v) for v in allq.values()],
                  "Behavioral": [sum(q["category"] == "Behavioral" for q in v) for v in allq.values()]})
        for role_name, v in allq.items():
            st.markdown(f"**{role_name}**")
            st.markdown("\n".join(f"{i + 1}. {q['question']}" for i, q in enumerate(v)))
        st.download_button("⬇ Download all roles (.txt)", ia.all_roles_text(6, S.get("iq_seed") or 0),
                           file_name="interview_questions_all_roles.txt", key="iq_dl_all")


def _tab_simulation(opts, role):
    import html as _h
    import time
    sess = S.get("interview")
    if not sess:
        st.markdown('<div class="card"><h3>🎙 AI Interview Simulation</h3>'
                    '<p class="sub">The AI interviewer asks questions one by one, scores each answer and gives feedback.</p></div>',
                    unsafe_allow_html=True)
        if role == "candidate":
            name = str(S.user["email"]).split("@")[0].title()
            email = S.user["email"]
            st.write(f"Candidate: **{name}**")
        else:
            if not S.cands:
                st.info("No candidates yet. Upload resumes in Resume Upload first.")
                return
            idx = st.selectbox("Candidate", list(range(len(S.cands))), key="sim_cand",
                               format_func=lambda i: f'{S.cands[i]["name"]} ({S.cands[i]["email"]})')
            name, email = S.cands[idx]["name"], S.cands[idx]["email"]
        job = st.selectbox("Job Position", list(opts), key="sim_job")
        n = st.slider("Number of questions", 3, 10, 5, key="sim_n")
        if st.button("▶ Start interview", key="sim_start"):
            o = opts[job]
            qs = ia.generate_questions(o["skills"], o["role"], o["experience"], n, ia.TYPES, seed=int(time.time()) % 1000)
            S.interview = ia.new_session(name, email, job, qs)
            rec = ia.ats_upsert(S.ats, name, email, job, stage="Interview", by=S.user["email"], note="AI interview started")
            ia.ats_save(S.ats)
            _ats_event("interview_started", rec)
            st.rerun()
        return

    msgs = "".join(f'<div class="m {k}">{_h.escape(t)}</div>' for k, t in sess["log"])
    status = "Completed" if sess["done"] else "Active session"
    st.markdown(f'<div class="card"><h3>🎙 AI Interview Simulation</h3><p class="sub">Candidate: {_h.escape(str(sess["candidate"]))} · {_h.escape(sess["job_title"])} '
                f'<span style="color:#22c55e;float:right">● {status}</span></p><div class="chat">{msgs}</div></div>', unsafe_allow_html=True)
    st.progress(min(1.0, sess["idx"] / len(sess["questions"])))

    if not sess["done"]:
        with st.form("ans_form", clear_on_submit=True):
            ans = st.text_area("Your answer", height=140, placeholder="Type your answer here...")
            sent = st.form_submit_button("Submit answer")
        if sent:
            if not ans.strip():
                st.warning("Type an answer first.")
            else:
                ia.submit_answer(sess, ans.strip())
                if sess["done"]:
                    rep = ia.final_report(sess)
                    rec = ia.ats_set_interview(S.ats, sess["email"], sess["job_title"], rep["overall"],
                                               rep["recommendation"], sess["candidate"])
                    ia.ats_save(S.ats)
                    _ats_event("interview_completed", rec)
                st.rerun()
        return

    rep = ia.final_report(sess)
    color = "#22c55e" if rep["overall"] >= 75 else "#f59e0b" if rep["overall"] >= 55 else "#ef4444"
    cats = "".join(f'<div><span>{_h.escape(k)}:</span> {v:.0f}%</div>' for k, v in rep["by_category"].items())
    st.markdown(f'<div class="card cand"><div><b>Interview report</b><div class="sub">{_h.escape(rep["recommendation"])}</div>'
                f'<div class="kv" style="margin-top:8px">{cats}</div></div>'
                f'<div class="ring" style="background:{color}">{rep["overall"]:.0f}%<small>Score</small></div></div>', unsafe_allow_html=True)
    if rep["strengths"]:
        st.success("Strong in: " + ", ".join(rep["strengths"]))
    if rep["weak"]:
        st.warning("Needs improvement: " + ", ".join(rep["weak"]))
    with st.expander("Question-wise scores"):
        st.table({"#": list(range(1, len(sess["answers"]) + 1)),
                  "Type": [a["category"] for a in sess["answers"]],
                  "Skill": [a["skill"] for a in sess["answers"]],
                  "Score": [a["score"] for a in sess["answers"]]})
    st.caption("Saved to the ATS pipeline.")
    if st.button("🔁 Start a new interview", key="sim_new"):
        S.interview = None
        st.rerun()


def _tab_ats(opts):
    import html as _h
    st.markdown('<div class="card"><h3>📌 ATS Pipeline</h3>'
                '<p class="sub">Track every candidate from Applied to Hired. Interview results sync here automatically.</p></div>',
                unsafe_allow_html=True)
    with st.expander("🔗 Connect an external ATS (optional webhook)"):
        url = st.text_input("Webhook URL (public https only)", key="ats_hook", placeholder="https://example.com/ats/webhook")
        if st.button("Send test event", key="ats_test"):
            ok, msg = ia.push_webhook(url, {"event": "test", "source": "Recruitment Copilot"})
            (st.success if ok else st.error)(msg)
        st.caption("Stage changes and interview results are posted to this URL as JSON. The URL is not saved after you close the app.")

    if S.cands:
        job = st.selectbox("Add matched candidates for job", list(opts), key="ats_job")
        if st.button("➕ Add candidates to pipeline", key="ats_add"):
            from matching_engine import evaluate_candidate
            o = opts[job]
            jd = dict(title=job, skills=o["skills"], experience_years=o["experience"])
            for c in S.cands:
                r = evaluate_candidate(c, jd)
                ia.ats_upsert(S.ats, c["name"], c["email"], job, match_score=r["Match Score"], by=S.user["email"])
            ia.ats_save(S.ats)
            st.success(f'{len(S.cands)} candidates are in the pipeline for "{job}".')
    else:
        st.info("Upload resumes first, then add candidates to the pipeline.")

    pipe = ia.ats_pipeline(S.ats)
    st.markdown(f'<div class="card">{tags(f"{s}: {len(v)}" for s, v in pipe.items())}</div>', unsafe_allow_html=True)
    if not S.ats:
        st.info("The pipeline is empty.")
        return
    f1, f2 = st.columns(2)
    stage_f = f1.selectbox("Stage", ["All"] + ia.STAGES, key="ats_f_stage")
    jobs_f = f2.selectbox("Job", ["All"] + sorted({r["job"] for r in S.ats.values()}), key="ats_f_job")
    recs = [r for r in S.ats.values() if (stage_f == "All" or r["stage"] == stage_f) and (jobs_f == "All" or r["job"] == jobs_f)]
    recs.sort(key=lambda r: r.get("match_score") or 0, reverse=True)
    for n_, r in enumerate(recs):
        ms = f'{r["match_score"]:.0f}%' if r.get("match_score") is not None else "-"
        its = f'{r["interview_score"]:.0f}%' if r.get("interview_score") is not None else "-"
        last = r["history"][-1]
        st.markdown(f'<div class="card"><b>{_h.escape(str(r["name"]))}</b> <span class="pill">{r["stage"]}</span>'
                    f'<div class="sub">{_h.escape(str(r["job"]))} · {_h.escape(str(r["email"]))}</div>'
                    f'<div class="kv" style="margin-top:6px"><div><span>Match:</span> {ms}</div><div><span>Interview:</span> {its}</div></div>'
                    f'<div class="sub" style="margin-top:4px">{_h.escape(str(r.get("recommendation") or ""))}</div>'
                    f'<div class="sub">Last: {_h.escape(str(last["note"]))} ({_h.escape(str(last["at"]))})</div></div>', unsafe_allow_html=True)
        a, b = st.columns([2, 1])
        new = a.selectbox("Move to", ia.STAGES, index=ia.STAGES.index(r["stage"]), key=f"ats_mv_{n_}", label_visibility="collapsed")
        if b.button("Update", key=f"ats_up_{n_}") and new != r["stage"]:
            ia.ats_move(S.ats, r["key"], new, by=S.user["email"])
            ia.ats_save(S.ats)
            _ats_event("stage_changed", S.ats[r["key"]])
            st.rerun()
    st.download_button("⬇ Export pipeline (CSV)", ia.ats_to_csv(S.ats), file_name="ats_pipeline.csv", mime="text/csv", key="ats_csv")


def page_interview():
    head("Interview Assistance & ATS Integration", "Generate interview questions, simulate interviews, and manage candidates", "Milestone 3", "o")
    if ia is None:
        st.error("interview_assistant.py is missing. Upload it to the GitHub repo.")
        return
    role = S.user["role"]
    names = ["📋 Questions", "🎙 AI Interview"] + (["📌 ATS"] if role != "candidate" else [])
    tabs = st.tabs(names)
    opts = _job_options()
    with tabs[0]:
        _tab_questions(opts)
    with tabs[1]:
        _tab_simulation(opts, role)
    if role != "candidate":
        with tabs[2]:
            _tab_ats(opts)


def page_jobs():
    import datetime
    import html as _h
    head("Job Postings", "Post new roles and manage open positions", "Milestone 2", "g")
    try:
        from matching_engine import parse_job
    except Exception as e:
        st.error(f"Matching engine could not be loaded: {e}")
        return

    st.markdown('<div class="card"><h3>➕ Post a new job</h3></div>', unsafe_allow_html=True)
    with st.form("job_form", clear_on_submit=True):
        title = st.text_input("Job title", placeholder="e.g. Senior ML Engineer")
        loc = st.text_input("Location", placeholder="e.g. Bangalore / Remote")
        desc = st.text_area("Job description", height=170,
                            placeholder="Paste the job description. Mention skills such as Python, SQL, AWS and experience such as 3 years.")
        submitted = st.form_submit_button("Post job")
    if submitted:
        if not title.strip() or not desc.strip():
            st.error("Enter a job title and a job description.")
        elif any(j["title"].lower() == title.strip().lower() for j in S.jobs):
            st.error("A job with this title is already posted. Use a different title or delete the old one.")
        else:
            jb = parse_job(desc, title.strip())
            S.jobs.insert(0, dict(title=title.strip(), location=loc.strip() or "-", description=desc.strip(),
                                  skills=jb["skills"], experience=jb["experience_years"],
                                  posted_by=S.user["email"], role=S.user["role"],
                                  date=datetime.date.today().isoformat()))
            persist_jobs()
            st.success(f'Job "{title.strip()}" posted.')
            if not jb["skills"]:
                st.warning("No known skills were detected in this description, so matching will be weak. Mention skills such as Python, SQL or AWS.")

    st.markdown(f'<div class="card" style="margin-bottom:0"><h3 style="font-size:16px;margin:0">Open positions ({len(S.jobs)})</h3></div>', unsafe_allow_html=True)
    if not S.jobs:
        st.info("No jobs posted yet. Use the form above to post the first job.")
        return
    for i, j in enumerate(list(S.jobs)):
        who = _h.escape(str(j.get("posted_by", "-")).split("@")[0].title())
        exp = f'{j.get("experience")} years' if j.get("experience") else "not specified"
        st.markdown(f'<div class="card"><b style="font-size:15px">{_h.escape(j["title"])}</b>'
                    f'<div class="sub">{_h.escape(str(j.get("location", "-")))} · Posted by {who} ({_h.escape(str(j.get("role", "-")).title())}) · {_h.escape(str(j.get("date", "-")))}</div>'
                    f'<div style="margin-top:8px">{tags(_h.escape(x) for x in j.get("skills", [])) or "<span class=sub>No skills detected</span>"}</div>'
                    f'<div class="sub" style="margin-top:6px">Experience: {exp}</div></div>', unsafe_allow_html=True)
        c1, c2, _ = st.columns([1.3, 1, 3])
        if c1.button("🎯 View matches", key=f"jobmatch_{i}"):
            S.job_choice = j["title"]
            S.page = "Candidates"
            st.rerun()
        if c2.button("🗑 Delete", key=f"jobdel_{i}"):
            S.jobs.pop(i)
            persist_jobs()
            st.rerun()


def page_analytics():
    head("Analytics", "Hiring analytics and reports")
    st.bar_chart({"Resumes processed": [120, 160, 110, 190, 140]})


def page_settings():
    head("Settings", "Account and notification preferences")
    st.write(f"Role: **{ROLES[S.user['role']]['label']}**  \nEmail: **{S.user['email']}**")


PAGES = {"Dashboard": page_dashboard, "Resume Upload": page_upload, "Candidates": page_candidates, "Job Postings": page_jobs,
         "Analytics": page_analytics, "Interview Assistant": page_interview, "Settings": page_settings}

# ---------------------------------------------------------------- router
if not S.user:
    login_page()
else:
    role = ROLES[S.user["role"]]
    with st.sidebar:
        st.markdown('<div class="logo"><div class="lg">RC</div>Recruitment Copilot</div>', unsafe_allow_html=True)
        for p in role["nav"]:
            if st.button(f"{ICON[p]}  {p}", key=f"nav_{p}", use_container_width=True, type="primary" if S.page == p else "secondary"):
                S.page = p
                st.rerun()
        nm = S.user["email"].split("@")[0].title()
        st.markdown(f'<div style="display:flex;gap:10px;align-items:center;border-top:1px solid #e5e7eb;padding-top:12px;margin-top:12px"><div style="width:34px;height:34px;border-radius:50%;background:#dbeafe;color:#2563eb;font-weight:600;display:grid;place-items:center">{nm[:1]}</div><div><b>{nm}</b><br><span class="sub">{role["label"]}</span></div></div>', unsafe_allow_html=True)
        if st.button("Sign out"):
            S.user = None
            st.rerun()
    PAGES[S.page if S.page in role["nav"] else role["nav"][0]]()

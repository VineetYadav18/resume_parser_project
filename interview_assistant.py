"""
Milestone 3 - Interview Assistant (lightweight, no extra libraries needed)

  1. Interview question generator   (many job roles, skills based)
  2. AI interview simulation        (ask -> evaluate answer -> follow-up -> report)
  3. ATS integration                (pipeline stages, history, CSV export, webhook)

Answers are scored with a transparent rule-based evaluator (keyword coverage,
answer depth, examples, STAR structure for behavioural questions). It is not a
language model, so it rewards covering the right concepts, not writing style.
"""

import csv
import io
import ipaddress
import json
import math
import random
import socket
import urllib.request
from datetime import datetime
from urllib.parse import urlparse

# ----------------------------------------------------------------------
# 1. QUESTION BANKS
# ----------------------------------------------------------------------
# keyword with "a|b" means either word counts as a hit
SKILL_BANK = {
    "Python": [
        ("Explain the difference between lists, tuples and dictionaries in Python and when you would use each.",
         ["list", "tuple", "dict|dictionary", "mutable", "immutable|hashable"]),
        ("How do you handle errors and keep your Python code clean, tested and maintainable?",
         ["exception|try", "test|pytest|unittest", "function|module", "readab|clean|pep8", "logging|log"]),
    ],
    "SQL": [
        ("What is the difference between INNER JOIN and LEFT JOIN? Give an example.",
         ["inner join", "left join", "null", "match", "table|rows"]),
        ("How would you find and fix a slow SQL query?",
         ["index", "explain|execution plan", "join", "where|filter", "select *|only needed columns"]),
    ],
    "AWS": [
        ("Which AWS services have you used, and how would you host a scalable web application on AWS?",
         ["ec2", "s3", "rds|database", "load balancer|elb", "auto scaling|autoscaling", "iam"]),
    ],
    "Docker": [
        ("What problem does Docker solve, and how are an image and a container different?",
         ["image", "container", "dockerfile", "portab|consisten|environment", "volume|registry"]),
    ],
    "Kubernetes": [
        ("Explain pods, deployments and services in Kubernetes.",
         ["pod", "deployment", "service", "scal", "replica|rolling update"]),
    ],
    "Machine Learning": [
        ("How do you detect and reduce overfitting in a machine learning model?",
         ["overfit", "regularization|regularisation|dropout", "cross-validation|cross validation|validation",
          "more data|augment", "early stopping|simpler model|feature selection"]),
        ("Walk me through building and evaluating a classifier on imbalanced data.",
         ["imbalanc", "precision|recall|f1", "smote|oversampl|undersampl|class weight",
          "confusion matrix|roc|auc", "split|validation"]),
    ],
    "Deep Learning": [
        ("Explain backpropagation and the role of the learning rate.",
         ["gradient", "loss", "weight", "learning rate", "layer|chain rule|backward"]),
    ],
    "TensorFlow": [
        ("How do you build, train and deploy a model with TensorFlow?",
         ["keras|model", "layer", "compile|loss|optimizer", "fit|train|epoch", "savedmodel|serving|tflite|deploy"]),
    ],
    "PyTorch": [
        ("What is a PyTorch tensor and how does autograd work?",
         ["tensor", "gpu|cuda", "autograd|gradient", "backward", "dataset|dataloader"]),
    ],
    "NLP": [
        ("How would you build a pipeline that extracts skills from resumes using NLP?",
         ["tokeniz", "ner|named entity", "spacy|transformers|bert", "preprocess|clean|normali",
          "embedding|vector|tf-idf|tfidf"]),
    ],
    "Computer Vision": [
        ("How would you build an image classifier and improve its accuracy?",
         ["cnn|convolution", "augment", "transfer learning|pretrained", "training|validation",
          "accuracy|precision|recall"]),
    ],
    "Data Analysis": [
        ("How do you clean and analyse a messy dataset before presenting insights?",
         ["missing|null", "duplicate", "outlier", "visuali", "insight|summary|statistic"]),
    ],
    "Statistics": [
        ("Explain p-value and confidence interval, and how you would run an A/B test.",
         ["hypothesis", "p-value|p value", "confidence interval", "sample size|significan", "control|variant|a/b"]),
    ],
    "Excel": [
        ("Which Excel features do you use for analysis, and how do you automate repeated reports?",
         ["vlookup|xlookup", "pivot", "formula", "macro|vba|power query", "chart"]),
    ],
    "Power BI": [
        ("How do you build a Power BI dashboard from raw data to the final report?",
         ["dax", "data model|relationship", "power query|etl|transform", "visual|chart", "filter|slicer|refresh"]),
    ],
    "Tableau": [
        ("How do you build an interactive Tableau dashboard?",
         ["data source|connect", "dimension|measure", "calculated field", "filter|parameter", "dashboard|story"]),
    ],
    "JavaScript": [
        ("Explain closures and how promises and async/await work in JavaScript.",
         ["closure|scope", "promise", "async|await", "callback", "event loop"]),
    ],
    "React": [
        ("How do state and props differ, and how do you avoid unnecessary re-renders in React?",
         ["state", "props", "hook|usestate|useeffect", "memo|usememo|usecallback", "component"]),
    ],
    "Node.js": [
        ("How does Node.js handle many requests at the same time?",
         ["event loop", "non-blocking|asynchronous|async", "single thread|single-thread", "callback|promise",
          "worker|cluster"]),
    ],
    "Java": [
        ("Explain the main OOP principles with a Java example.",
         ["encapsulation", "inheritance", "polymorphism", "abstraction", "interface|class"]),
    ],
    "Git": [
        ("How do you resolve a merge conflict, and which branching strategy do you follow?",
         ["branch", "merge|rebase", "conflict", "pull request|review", "commit"]),
    ],
    "FastAPI": [
        ("How would you build and secure a REST API with FastAPI?",
         ["endpoint|route", "pydantic|validation", "async", "authentication|oauth|jwt|token",
          "swagger|openapi|documentation"]),
    ],
    "Django": [
        ("When would you choose Django, and what does its ORM give you?",
         ["orm", "model", "admin", "batteries|full-stack|framework", "migration"]),
    ],
    "Flask": [
        ("When would you choose Flask over a larger framework?",
         ["lightweight|micro", "route", "blueprint|extension", "flexib", "api"]),
    ],
    "Linux": [
        ("Which Linux commands do you use to troubleshoot a misbehaving server?",
         ["grep", "ps|top", "log|journalctl|tail", "permission|chmod", "disk|df|du"]),
    ],
    "MongoDB": [
        ("When would you choose MongoDB over a relational database?",
         ["document", "schema", "scal", "join|relationship", "index"]),
    ],
    "PostgreSQL": [
        ("How do indexes and transactions work in PostgreSQL?",
         ["index", "transaction", "acid", "isolation|lock", "vacuum|explain"]),
    ],
    "Azure": [
        ("Which Azure services have you used, and how do you choose between VMs, containers and serverless?",
         ["compute|vm", "storage", "container", "serverless|function", "cost|monitor"]),
    ],
    "GCP": [
        ("Which Google Cloud services have you used, and how do you choose between VMs, containers and serverless?",
         ["compute|vm", "storage|bigquery", "container|gke", "serverless|function|cloud run", "cost|monitor"]),
    ],
}

GENERIC_SKILL_Q = (
    "Describe a project where you used {skill}. What was your role and what was the outcome?",
    ["project", "used|implemented|built", "result|outcome|improv", "role|team", "challenge"],
)

ROLE_PRESETS = {
    "Data Scientist": dict(
        skills=["Python", "Machine Learning", "SQL", "Statistics", "Data Analysis"], experience=3,
        scenarios=[
            ("Your model has 95% accuracy but the business says it is not useful. How do you investigate?",
             ["metric|precision|recall", "business", "imbalanc|baseline", "error analysis|false", "stakeholder|communicat"]),
            ("Stakeholders ask you to predict customer churn. How do you take this from idea to result?",
             ["data|collect", "feature", "model", "evaluate|metric", "deploy|present|action"]),
        ]),
    "ML Engineer": dict(
        skills=["Python", "Machine Learning", "Deep Learning", "TensorFlow", "Docker", "AWS"], experience=4,
        scenarios=[
            ("How would you deploy a model to production and monitor it afterwards?",
             ["deploy|api|serving", "monitor", "drift", "retrain", "version|mlflow|ci/cd|pipeline"]),
            ("A model that worked offline is failing in production. How do you investigate?",
             ["drift|distribution", "feature|pipeline", "log|monitor", "skew|mismatch", "rollback|baseline"]),
        ]),
    "Data Analyst": dict(
        skills=["SQL", "Excel", "Power BI", "Tableau", "Data Analysis"], experience=2,
        scenarios=[
            ("Sales dropped 15% last month. How would you find out why?",
             ["segment|breakdown", "trend|compare", "data quality|validate", "hypothes", "recommend|action|stakeholder"]),
        ]),
    "Backend Developer": dict(
        skills=["Python", "FastAPI", "SQL", "Docker", "Git"], experience=3,
        scenarios=[
            ("Your API response time doubled after a release. How do you debug it?",
             ["profil|monitor|log", "database|query", "cache|caching", "rollback|revert", "load|test"]),
        ]),
    "Frontend Developer": dict(
        skills=["JavaScript", "React", "Git"], experience=2,
        scenarios=[
            ("A page loads slowly on mobile. How do you improve it?",
             ["lighthouse|performance|measure", "lazy|code splitting|bundle", "image|compress", "cache|cdn", "render"]),
        ]),
    "DevOps Engineer": dict(
        skills=["Docker", "Kubernetes", "AWS", "Linux", "Git"], experience=4,
        scenarios=[
            ("Production is down after a deployment. What are your first steps?",
             ["rollback|revert", "log|monitor", "communicat|incident|stakeholder", "root cause|postmortem", "alert"]),
        ]),
    "Full Stack Developer": dict(
        skills=["JavaScript", "React", "Node.js", "SQL", "Git"], experience=3,
        scenarios=[
            ("How would you design a job portal where candidates apply and recruiters review applications?",
             ["database|schema", "api|rest", "authentication|auth", "frontend|ui", "scal|deploy"]),
        ]),
}

GENERIC_SCENARIOS = [
    ("You have two weeks to deliver a feature with unclear requirements. How do you proceed?",
     ["clarif|ask|requirement", "prioriti", "plan|milestone|break down", "communicat|stakeholder", "test|review"]),
]

SENIOR_Q = (
    "As a senior team member, how do you mentor juniors and make technical trade-offs?",
    ["mentor|guide|review", "decision|trade-off|tradeoff", "document", "team", "standard|best practice"],
)

BEHAVIORAL = [
    "Tell me about a time you worked in a team to meet a tight deadline.",
    "Describe a conflict with a colleague and how you resolved it.",
    "Tell me about a mistake you made at work and what you learned from it.",
    "Describe a time you had to learn a new technology quickly.",
    "Tell me about a time you explained a complex idea to a non-technical person.",
    "Describe the project you are most proud of and your contribution to it.",
]

# STAR structure groups for behavioural answers
STAR = [
    ["situation", "context", "background", "when i", "at my"],
    ["task", "goal", "responsib", "objective", "needed to"],
    ["i did", "i decided", "i built", "i led", "i created", "i implemented", "i worked", "i organi", "i took"],
    ["result", "outcome", "achiev", "improv", "learn", "impact", "reduced", "increased", "successful"],
]

TYPES = ("Technical", "Scenario", "Behavioral")


def _difficulty(exp):
    try:
        exp = float(exp or 0)
    except (TypeError, ValueError):
        exp = 0
    return "Junior" if exp < 2 else "Mid-level" if exp < 5 else "Senior"


def _mk(qid, cat, skill, text, kws, diff):
    mins = "3-5 min" if cat != "Behavioral" else "2-4 min"
    return dict(id=qid, category=cat, skill=skill, question=text, keywords=list(kws), difficulty=diff, minutes=mins)


def generate_questions(skills, role=None, experience_years=0, n=8, types=TYPES, seed=0):
    """Return a list of question dicts for a skill list / role."""
    rng = random.Random(seed)
    diff = _difficulty(experience_years)
    types = [t for t in TYPES if t in (types or TYPES)]
    seen, skill_list = set(), []
    for s in skills or []:
        if str(s).lower() not in seen:
            seen.add(str(s).lower())
            skill_list.append(str(s))

    # pools
    tech_first, tech_second = [], []
    for s in skill_list:
        pool = list(SKILL_BANK.get(s) or [(GENERIC_SKILL_Q[0].format(skill=s), GENERIC_SKILL_Q[1])])
        rng.shuffle(pool)
        tech_first.append((s, pool[0]))
        if len(pool) > 1:
            tech_second.append((s, pool[1]))
    rng.shuffle(tech_first)
    rng.shuffle(tech_second)
    tech_pool = tech_first + tech_second

    scen_src = list((ROLE_PRESETS.get(role) or {}).get("scenarios", [])) + list(GENERIC_SCENARIOS)
    if _difficulty(experience_years) == "Senior":
        scen_src.insert(0, SENIOR_Q)
    scen_pool = [("", q) for q in scen_src]

    beh = list(BEHAVIORAL)
    rng.shuffle(beh)
    beh_pool = [("", (q, [])) for q in beh]

    pools = {"Technical": tech_pool, "Scenario": scen_pool, "Behavioral": beh_pool}
    weights = {"Technical": 0.5, "Scenario": 0.2, "Behavioral": 0.3}
    total_w = sum(weights[t] for t in types) or 1
    counts = {t: max(1, round(n * weights[t] / total_w)) for t in types}
    counts = {t: min(counts[t], len(pools[t])) for t in types}
    # fix the total
    order = list(types)
    guard = 0
    while sum(counts.values()) < n and guard < 100:
        guard += 1
        for t in order:
            if sum(counts.values()) < n and counts[t] < len(pools[t]):
                counts[t] += 1
    while sum(counts.values()) > n:
        big = max(counts, key=lambda k: counts[k])
        if counts[big] <= 1:
            break
        counts[big] -= 1

    out = []
    for t in TYPES:
        if t not in counts:
            continue
        for skill, (text, kws) in pools[t][:counts[t]]:
            out.append(_mk(len(out) + 1, t, skill or ("General" if t == "Scenario" else "Behavioral"), text, kws, diff))
    return out


def generate_for_all_roles(n=6, seed=0):
    return {role: generate_questions(v["skills"], role, v["experience"], n, TYPES, seed)
            for role, v in ROLE_PRESETS.items()}


def questions_to_text(title, questions):
    lines = [f"Interview questions - {title}", ""]
    for i, q in enumerate(questions, 1):
        lines.append(f"{i}. [{q['category']} | {q['skill']} | {q['difficulty']}] {q['question']}")
    return "\n".join(lines) + "\n"


def all_roles_text(n=6, seed=0):
    parts = []
    for role, qs in generate_for_all_roles(n, seed).items():
        parts.append(questions_to_text(role, qs))
    return "\n".join(parts)


# ----------------------------------------------------------------------
# 2. ANSWER EVALUATION + INTERVIEW SIMULATION
# ----------------------------------------------------------------------
def _hit(alt_string, text):
    return any(a.strip() and a.strip() in text for a in alt_string.split("|"))


def _label(score):
    return "Strong" if score >= 75 else "Average" if score >= 50 else "Needs work"


def evaluate_answer(question, answer):
    """Score one answer 0-100 and explain why."""
    text = (answer or "").lower().strip()
    words = len(text.split())
    if not text:
        return dict(score=0, label="Needs work", hits=[], missing=list(question.get("keywords", [])),
                    feedback="No answer given.", tips=["Try to answer in at least 3-4 sentences."], star=0)

    length = 20 if words < 15 else 50 if words < 40 else 80 if words < 80 else 100
    has_example = any(p in text for p in ("for example", "for instance", "in my project", "i used", "i built",
                                          "i implemented", "i worked", "we used", "e.g."))
    has_number = any(ch.isdigit() for ch in text)
    example = 100 if has_example else 50 if has_number else 0

    tips, hits, missing, star = [], [], [], 0
    if question["category"] == "Behavioral":
        groups = sum(1 for g in STAR if any(p in text for p in g))
        star = round(groups / 4 * 100)
        score = 0.5 * star + 0.3 * length + 0.2 * (100 if has_number else example)
        names = ["situation", "task", "action", "result"]
        missing = [names[i] for i, g in enumerate(STAR) if not any(p in text for p in g)]
        if missing:
            tips.append("Use the STAR method. Add the " + ", ".join(missing) + ".")
    else:
        kws = question.get("keywords", [])
        for k in kws:
            (hits if _hit(k, text) else missing).append(k.split("|")[0])
        need = max(1, math.ceil(0.6 * len(kws)))
        kw_score = min(100, len(hits) / need * 100) if kws else 60
        score = 0.6 * kw_score + 0.25 * length + 0.15 * example
        if missing:
            tips.append("Also cover: " + ", ".join(missing[:4]) + ".")
        if not has_example:
            tips.append("Add a real example from your work.")
    if words < 40:
        tips.append("Your answer is short. Explain in more detail.")
    score = int(round(max(0, min(100, score))))
    fb = {"Strong": "Good answer.", "Average": "Decent answer, but it can be stronger.",
          "Needs work": "This answer needs more depth."}[_label(score)]
    return dict(score=score, label=_label(score), hits=hits, missing=missing, feedback=fb, tips=tips, star=star)


def _followup(question, ev):
    if ev["score"] >= 75:
        return None
    if question["category"] == "Behavioral":
        return "Can you tell me more about the result and what you personally did?"
    if ev["missing"]:
        return "Can you expand on " + ", ".join(ev["missing"][:3]) + "?"
    return "Can you give a specific example from your experience?"


def _ask(sess):
    q = sess["questions"][sess["idx"]]
    return f"Question {sess['idx'] + 1} of {len(sess['questions'])} ({q['category']}): {q['question']}"


def new_session(name, email, job_title, questions):
    sess = dict(candidate=name, email=email, job_title=job_title, questions=questions, answers=[], idx=0,
                done=False, log=[], started=datetime.now().isoformat(timespec="seconds"))
    sess["log"].append(("a", f"Hello {name}, I'm your AI interviewer for the {job_title} role. "
                              f"I will ask {len(questions)} questions. Answer in a few sentences, with examples."))
    sess["log"].append(("a", _ask(sess)))
    return sess


def submit_answer(sess, answer):
    """Evaluate the answer, update the chat log and move to the next question."""
    if sess["done"]:
        return None
    q = sess["questions"][sess["idx"]]
    ev = evaluate_answer(q, answer)
    sess["answers"].append(dict(question=q["question"], category=q["category"], skill=q["skill"],
                                answer=answer, **{k: ev[k] for k in ("score", "label", "hits", "missing", "tips")}))
    sess["log"].append(("u", answer))
    msg = f"Score: {ev['score']}/100 ({ev['label']}). {ev['feedback']}"
    if ev["tips"]:
        msg += " " + ev["tips"][0]
    fu = _followup(q, ev)
    if fu:
        msg += " " + fu
    sess["log"].append(("a", msg))
    sess["idx"] += 1
    if sess["idx"] >= len(sess["questions"]):
        sess["done"] = True
        sess["log"].append(("a", "That was the last question. Thank you! Your interview report is ready below."))
    else:
        sess["log"].append(("a", _ask(sess)))
    return ev


def final_report(sess):
    ans = sess["answers"]
    if not ans:
        return dict(overall=0, by_category={}, strengths=[], weak=[], recommendation="Not enough data", answered=0)
    overall = round(sum(a["score"] for a in ans) / len(ans), 1)
    by_cat = {}
    for a in ans:
        by_cat.setdefault(a["category"], []).append(a["score"])
    by_cat = {k: round(sum(v) / len(v), 1) for k, v in by_cat.items()}
    strengths = [a["skill"] for a in ans if a["score"] >= 70 and a["skill"] not in ("Behavioral", "General")]
    weak = [a["skill"] for a in ans if a["score"] < 50 and a["skill"] not in ("Behavioral", "General")]
    if overall >= 75:
        rec = "Strong - recommend next round / offer"
    elif overall >= 55:
        rec = "Average - consider a second interview"
    else:
        rec = "Not recommended at this time"
    return dict(overall=overall, by_category=by_cat, strengths=sorted(set(strengths)), weak=sorted(set(weak)),
                recommendation=rec, answered=len(ans))


# ----------------------------------------------------------------------
# 3. ATS INTEGRATION
# ----------------------------------------------------------------------
STAGES = ["Applied", "Screening", "Interview", "Offer", "Hired", "Rejected"]
ATS_FILE = "ats.json"


def ats_load(path=ATS_FILE):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def ats_save(data, path=ATS_FILE):
    try:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False)
        return True
    except Exception:
        return False


def ats_key(email, job_title):
    return f"{str(email).strip().lower()}|{str(job_title).strip().lower()}"


def _now():
    return datetime.now().isoformat(timespec="seconds")


def ats_upsert(data, name, email, job_title, stage="Applied", match_score=None, by="system", note=""):
    """Create the record if new (with the given stage); otherwise only refresh details."""
    k = ats_key(email, job_title)
    rec = data.get(k)
    if rec is None:
        rec = dict(key=k, name=name, email=email, job=job_title, stage=stage, match_score=match_score,
                   interview_score=None, recommendation=None,
                   history=[dict(stage=stage, by=by, note=note or "Added to pipeline", at=_now())])
        data[k] = rec
    else:
        rec["name"] = name or rec["name"]
        if match_score is not None:
            rec["match_score"] = match_score
        if stage and rec["stage"] != stage and STAGES.index(stage) > STAGES.index(rec["stage"]) \
                and rec["stage"] not in ("Hired", "Rejected"):
            ats_move(data, k, stage, by=by, note=note)
    return data[k]


def ats_move(data, key, stage, by="system", note=""):
    if stage not in STAGES or key not in data:
        return False
    rec = data[key]
    if rec["stage"] == stage:
        return True
    rec["stage"] = stage
    rec["history"].append(dict(stage=stage, by=by, note=note or f"Moved to {stage}", at=_now()))
    return True


def ats_set_interview(data, email, job_title, score, recommendation, name=""):
    k = ats_key(email, job_title)
    if k not in data:
        ats_upsert(data, name or str(email).split("@")[0].title(), email, job_title, stage="Interview")
    rec = data[k]
    rec["interview_score"] = score
    rec["recommendation"] = recommendation
    rec["history"].append(dict(stage=rec["stage"], by="AI interview", at=_now(),
                               note=f"Interview score {score}: {recommendation}"))
    return rec


def ats_pipeline(data):
    out = {s: [] for s in STAGES}
    for rec in data.values():
        out.setdefault(rec["stage"], []).append(rec)
    return out


def ats_to_csv(data):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Candidate", "Email", "Job", "Stage", "Match Score", "Interview Score", "Recommendation", "Last Update"])
    for rec in data.values():
        last = rec["history"][-1]["at"] if rec.get("history") else ""
        w.writerow([rec["name"], rec["email"], rec["job"], rec["stage"], rec.get("match_score") or "",
                    rec.get("interview_score") or "", rec.get("recommendation") or "", last])
    return buf.getvalue()


def _public_host(host):
    try:
        for info in socket.getaddrinfo(host, None):
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                return False
        return True
    except Exception:
        return False


def push_webhook(url, payload, timeout=8, allow_private=False):
    """POST a JSON event to an external ATS / automation URL. Returns (ok, message)."""
    try:
        u = urlparse((url or "").strip())
        if u.scheme not in ("https", "http") or not u.hostname:
            return False, "Enter a valid URL that starts with https://"
        if not allow_private and (u.scheme != "https" or not _public_host(u.hostname)):
            return False, "Only public https:// URLs are allowed."
        req = urllib.request.Request(url.strip(), data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return (200 <= resp.status < 300), f"HTTP {resp.status}"
    except Exception as e:
        return False, f"Failed: {e}"

"""
Milestone 2 - Candidate Matching Engine (lightweight version)

Sections
  1. Job Description Parser
  2. Skill normalisation (synonyms)
  3. Embedding generator (TF-IDF by default, transformer optional)
  4. Semantic matching
  5. Skill / Experience / Education scores
  6. Hiring score
  7. Skill gap + learning recommendations
  8. Candidate evaluation, ranking, skill-gap report
  9. REST API router (FastAPI, optional)

Only needs: scikit-learn  (add it to requirements.txt)
"""

import os
import re

# ----------------------------------------------------------------------
# 1 + 2. SKILLS, SYNONYMS, JOB DESCRIPTION PARSER
# ----------------------------------------------------------------------
SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go",
    "SQL", "PostgreSQL", "MySQL", "MongoDB", "Excel", "Power BI",
    "Tableau", "Pandas", "NumPy", "Git", "Linux",
    "AWS", "Azure", "GCP", "Docker", "Kubernetes",
    "FastAPI", "Flask", "Django", "Streamlit", "React", "Node.js",
    "Machine Learning", "Deep Learning", "NLP", "Computer Vision",
    "Data Analysis", "Artificial Intelligence", "Statistics",
    "TensorFlow", "PyTorch", "Scikit-learn", "spaCy",
]

# alias (lower case)  ->  canonical skill name
SYNONYMS = {
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "js": "JavaScript",
    "py": "Python",
    "ai": "Artificial Intelligence",
    "natural language processing": "NLP",
    "postgres": "PostgreSQL",
    "k8s": "Kubernetes",
    "sklearn": "Scikit-learn",
    "scikit learn": "Scikit-learn",
    "nodejs": "Node.js",
    "node": "Node.js",
    "reactjs": "React",
    "ms excel": "Excel",
    "powerbi": "Power BI",
    "data analytics": "Data Analysis",
    "amazon web services": "AWS",
    "google cloud": "GCP",
    "cv": "Computer Vision",
}

_CANON = {s.lower(): s for s in SKILLS}


def _load_extra_skills(path="skills.csv"):
    """Optional: add skills from skills.csv (first column) if the file exists."""
    if not os.path.exists(path):
        return
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                name = line.split(",")[0].strip().strip('"')
                if name and name.lower() not in _CANON and name.lower() != "skill":
                    _CANON[name.lower()] = name
    except Exception:
        pass


_load_extra_skills()


def canonical_skill(skill):
    """'ml' -> 'Machine Learning', 'python' -> 'Python'."""
    key = str(skill).strip().lower()
    if key in SYNONYMS:
        return SYNONYMS[key]
    return _CANON.get(key, str(skill).strip())


def normalize_skills(skills):
    """Canonical names, no duplicates, order kept."""
    out, seen = [], set()
    for s in skills or []:
        c = canonical_skill(s)
        if c and c.lower() not in seen:
            seen.add(c.lower())
            out.append(c)
    return out


def _phrase_regex(phrase):
    return re.compile(
        r"(?<![A-Za-z0-9+#.])" + re.escape(phrase) + r"(?![A-Za-z0-9+#])",
        re.IGNORECASE,
    )


def extract_jd_skills(text):
    """Find known skills (and their synonyms) inside a job description."""
    text = text or ""
    found, seen = [], set()
    phrases = list(_CANON.keys()) + list(SYNONYMS.keys())
    for p in phrases:
        if _phrase_regex(p).search(text):
            c = canonical_skill(p)
            if c.lower() not in seen:
                seen.add(c.lower())
                found.append(c)
    return found


def extract_jd_experience(text):
    """'3 years', '3+ yrs', '2-4 years' -> smallest number found (0 if none)."""
    nums = re.findall(
        r"(\d+)\s*(?:\+|-\s*\d+)?\s*(?:years?|yrs?)", text or "", re.IGNORECASE
    )
    return min(int(n) for n in nums) if nums else 0


def parse_job(text, title="Job"):
    return {
        "title": title,
        "skills": extract_jd_skills(text),
        "experience_years": extract_jd_experience(text),
    }


# ----------------------------------------------------------------------
# 3 + 4. EMBEDDINGS AND SEMANTIC MATCHING
# ----------------------------------------------------------------------
def _expand(text):
    """Make multi-word skills single tokens: 'Machine Learning' -> 'machine_learning'."""
    text = (text or "").lower()
    for skill in sorted(_CANON.values(), key=len, reverse=True):
        text = text.replace(skill.lower(), skill.lower().replace(" ", "_"))
    return text


def generate_embedding(texts):
    """
    Default: TF-IDF vectors (tiny, works on Streamlit free hosting).
    Optional: set env USE_TRANSFORMERS=1 and install sentence-transformers
    to use 'all-MiniLM-L6-v2' instead (heavy - not for free hosting).
    """
    if os.environ.get("USE_TRANSFORMERS") == "1":
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer("all-MiniLM-L6-v2")
        return model.encode(list(texts))

    from sklearn.feature_extraction.text import TfidfVectorizer

    vec = TfidfVectorizer(token_pattern=r"[a-z0-9_+#.]+", ngram_range=(1, 1))
    return vec.fit_transform([_expand(t) for t in texts]).toarray()


def profile_to_text(candidate):
    skills = normalize_skills(candidate.get("skills", []))
    edu = candidate.get("education", []) or []
    if isinstance(edu, str):
        edu = [edu]
    return "Skills: " + " ".join(skills) + " Education: " + " ".join(map(str, edu))


def jd_to_text(job):
    return "Skills: " + " ".join(normalize_skills(job.get("skills", [])))


def semantic_match(candidate_text, jd_text):
    from sklearn.metrics.pairwise import cosine_similarity

    emb = generate_embedding([candidate_text, jd_text])
    sim = cosine_similarity([emb[0]], [emb[1]])[0][0]
    return round(float(sim) * 100, 2)


# ----------------------------------------------------------------------
# 5. INDIVIDUAL SCORES
# ----------------------------------------------------------------------
def skill_score(candidate_skills, jd_skills):
    cand = {s.lower() for s in normalize_skills(candidate_skills)}
    jd = {s.lower() for s in normalize_skills(jd_skills)}
    if not jd:
        return 0.0
    return round(len(cand & jd) / len(jd) * 100, 2)


def experience_score(candidate_exp, required_exp):
    try:
        candidate_exp = float(candidate_exp or 0)
        required_exp = float(required_exp or 0)
    except (TypeError, ValueError):
        return 0.0
    if required_exp <= 0 or candidate_exp >= required_exp:
        return 100.0
    return round(candidate_exp / required_exp * 100, 2)


_PREFERRED_EDU = [
    "b.tech", "btech", "b.e", "m.tech", "mtech", "mca", "bca",
    "b.sc", "m.sc", "bachelor", "master", "phd", "computer science",
]


def education_score(candidate_education):
    if isinstance(candidate_education, str):
        candidate_education = [candidate_education]
    for edu in candidate_education or []:
        e = str(edu).lower()
        if any(p in e for p in _PREFERRED_EDU):
            return 100.0
    return 50.0


# ----------------------------------------------------------------------
# 6. HIRING SCORE
# ----------------------------------------------------------------------
def hiring_score(skill, semantic, experience, education):
    return round(
        skill * 0.40 + semantic * 0.30 + experience * 0.20 + education * 0.10, 2
    )


# ----------------------------------------------------------------------
# 7. SKILL GAP + LEARNING PATH
# ----------------------------------------------------------------------
COURSES = {
    "AWS": "AWS Certified Cloud Practitioner",
    "Docker": "Docker for Developers",
    "Kubernetes": "Kubernetes for Beginners",
    "TensorFlow": "TensorFlow Developer Certificate",
    "PyTorch": "Deep Learning with PyTorch",
    "Machine Learning": "Machine Learning Specialization",
    "Deep Learning": "Deep Learning Specialization",
    "SQL": "SQL for Data Analysis",
    "Python": "Python for Everybody",
    "NLP": "Natural Language Processing Specialization",
    "FastAPI": "FastAPI - The Complete Course",
}


def generate_skill_gap(candidate_skills, jd_skills):
    cand = {s.lower() for s in normalize_skills(candidate_skills)}
    return [s for s in normalize_skills(jd_skills) if s.lower() not in cand]


def learning_path(missing_skills):
    return {s: COURSES.get(s, f"Learn {s}") for s in missing_skills}


# ----------------------------------------------------------------------
# 8. EVALUATION, RANKING, SKILL-GAP REPORT
# ----------------------------------------------------------------------
def _exp_of(candidate):
    return candidate.get("experience_years", candidate.get("experience", 0))


def _label(score):
    if score >= 75:
        return "Strong match - shortlist"
    if score >= 55:
        return "Possible match - review"
    return "Weak match"


def evaluate_candidate(candidate, job):
    semantic = semantic_match(profile_to_text(candidate), jd_to_text(job))
    skills = skill_score(candidate.get("skills", []), job.get("skills", []))
    exp = experience_score(_exp_of(candidate), job.get("experience_years", 0))
    edu = education_score(candidate.get("education", []))
    final = hiring_score(skills, semantic, exp, edu)

    cand_norm = normalize_skills(candidate.get("skills", []))
    jd_norm = normalize_skills(job.get("skills", []))
    gap = generate_skill_gap(cand_norm, jd_norm)
    matched = [s for s in jd_norm if s not in gap]

    return {
        "Candidate": candidate.get("name", "-"),
        "Job Role": job.get("title", "Job"),
        "Match Score": final,
        "Semantic Score": semantic,
        "Skill Score": skills,
        "Experience Score": exp,
        "Education Score": edu,
        "Matched Skills": matched,
        "Missing Skills": gap,
        "Recommendations": learning_path(gap),
        "Verdict": _label(final),
    }


def rank_candidates(candidates, job):
    results = [evaluate_candidate(c, job) for c in candidates]
    results.sort(key=lambda r: r["Match Score"], reverse=True)
    for i, r in enumerate(results, 1):
        r["Rank"] = i
    return results


def skill_gap_reports(candidates, job):
    """Skill-gap report for EVERY candidate (even those with nothing missing)."""
    return [
        {
            "Candidate": r["Candidate"],
            "Job Role": r["Job Role"],
            "Match Score": r["Match Score"],
            "Matched Skills": r["Matched Skills"],
            "Missing Skills": r["Missing Skills"],
            "Recommendations": r["Recommendations"],
        }
        for r in rank_candidates(candidates, job)
    ]


# ----------------------------------------------------------------------
# 9. REST API (optional - only if fastapi is installed)
# ----------------------------------------------------------------------
try:
    from fastapi import APIRouter
    from pydantic import BaseModel
    from typing import List, Optional

    class CandidateIn(BaseModel):
        name: str
        skills: List[str] = []
        education: List[str] = []
        experience_years: float = 0

    class MatchRequest(BaseModel):
        job_description: str
        job_title: Optional[str] = "Job"
        candidates: List[CandidateIn]

    router = APIRouter()

    @router.post("/match-candidates")
    def match_candidates(req: MatchRequest):
        job = parse_job(req.job_description, req.job_title)
        cands = [c.dict() for c in req.candidates]
        return {"job": job, "results": rank_candidates(cands, job)}

    @router.post("/skill-gap-report")
    def skill_gap_report(req: MatchRequest):
        job = parse_job(req.job_description, req.job_title)
        cands = [c.dict() for c in req.candidates]
        return {"job": job, "reports": skill_gap_reports(cands, job)}

except ImportError:  # fastapi not installed - the rest still works
    router = None

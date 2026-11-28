"""
helpers.py - Multi-Dimensional Job Matching Algorithm, Executive Calculations, and Export Utilities
Part of RESUMATE – AI-Powered Resume Parser

Features:
- Multi-Dimensional Talent Matching Algorithm:
    1. Technical Skill Coverage (50% weight)
    2. Role & Title Alignment (20% weight)
    3. Experience Level Alignment (15% weight)
    4. Contextual Semantic Similarity (15% weight)
- Hiring Recommendation Classification (Strong, Moderate, Low Alignment)
- Batch Candidate Ranking against any Job Description in milliseconds
- Mandatory ethical AI recruiter disclaimer
- High-performance data flattening and CSV / Excel exports
"""

import io
import re
from typing import Dict, Any, List, Tuple, Optional
import pandas as pd
from skills import extract_skills

ETHICAL_AI_DISCLAIMER = (
    "⚖️ **Recruiter Notice on Automated Screening:**\n"
    "This keyword matching score is an automated technical screening heuristic based on detected "
    "keywords and textual similarity. It is strictly an assistive reference and **MUST NOT** be used "
    "as an autonomous hiring or disqualification decision. Recruiters are strongly advised to evaluate "
    "candidates holistically through portfolio reviews, interviews, and real-world assessments."
)


def extract_required_experience_from_jd(jd_text: str) -> float:
    """Extracts minimum required years of experience from a Job Description."""
    match = re.search(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)(?:\s+of)?(?:\s+experience)?", jd_text, re.IGNORECASE)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return 0.0
    return 0.0


def calculate_experience_score(candidate_exp_str: str, jd_min_exp: float) -> float:
    """Compares candidate experience years against JD requirement."""
    if jd_min_exp <= 0.0:
        return 95.0  # No explicit experience requirement stated in JD

    num_match = re.search(r"(\d+(?:\.\d+)?)", candidate_exp_str)
    if not num_match:
        return 50.0  # Experience not specified

    cand_years = float(num_match.group(1))
    if cand_years >= jd_min_exp:
        return 100.0
    elif cand_years >= (jd_min_exp * 0.75):
        return 80.0
    elif cand_years >= (jd_min_exp * 0.5):
        return 60.0
    else:
        return 40.0


def calculate_role_alignment(candidate_roles: List[str], jd_text: str) -> float:
    """
    Calculates how closely candidate past job titles match keywords in the JD.
    Takes the maximum alignment score across all detected candidate roles.
    """
    if not candidate_roles:
        return 60.0

    jd_lower = jd_text.lower()
    best_role_score = 0.0

    for role in candidate_roles:
        role_words = [w for w in role.lower().split() if len(w) > 3]
        if not role_words:
            continue
        matched_words = sum(1 for w in role_words if w in jd_lower)
        score = (matched_words / len(role_words)) * 100.0
        if score > best_role_score:
            best_role_score = score

    return min(100.0, max(50.0, round(best_role_score, 1)))


def calculate_jd_match(resume_text: str, jd_text: str, candidate_skills: List[str], candidate_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Multi-Dimensional Talent Alignment Engine.
    Computes a balanced score combining skill coverage, role match, experience match, and semantic similarity.
    """
    if not jd_text.strip() or not resume_text.strip():
        return {
            "overall_score": 0.0,
            "skill_match_score": 0.0,
            "role_score": 0.0,
            "experience_score": 0.0,
            "text_similarity_score": 0.0,
            "matched_skills": [],
            "missing_skills": [],
            "jd_skills_required": [],
            "recommendation": "Incomplete Data",
            "recommendation_color": "#64748b",
            "disclaimer": ETHICAL_AI_DISCLAIMER,
        }

    # 1. Skill Coverage (50% weight)
    jd_skills_info = extract_skills(jd_text)
    jd_skills = jd_skills_info.get("all_skills", [])

    candidate_skills_lower = {s.lower() for s in candidate_skills}
    matched_skills = []
    missing_skills = []

    for skill in jd_skills:
        if skill.lower() in candidate_skills_lower:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    if jd_skills:
        skill_score = (len(matched_skills) / len(jd_skills)) * 100.0
    else:
        skill_score = 65.0

    # 2. Experience Alignment (15% weight)
    cand_exp_str = "Not Found"
    cand_roles = []
    if candidate_data:
        cand_exp_str = candidate_data.get("experience", {}).get("years_experience", "Not Found")
        cand_roles = candidate_data.get("experience", {}).get("roles", [])

    jd_min_exp = extract_required_experience_from_jd(jd_text)
    exp_score = calculate_experience_score(cand_exp_str, jd_min_exp)

    # 3. Role & Title Alignment (20% weight)
    role_score = calculate_role_alignment(cand_roles, jd_text)

    # 4. Semantic Contextual Similarity (15% weight)
    text_sim_score = skill_score
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity

        vectorizer = TfidfVectorizer(stop_words="english", max_features=1000, ngram_range=(1, 2))
        tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
        raw_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        # Rescale raw cosine similarity (typically 0.15 - 0.55 for resume-JD pairs) to a 0-100 scale
        scaled_sim = min(100.0, round(raw_sim * 180.0, 1))
        text_sim_score = max(0.0, scaled_sim)
    except Exception:
        text_sim_score = skill_score

    # 5. Composite Score Calculation
    # 50% Skills + 20% Role + 15% Experience + 15% Semantic Context
    overall_score = (
        0.50 * skill_score +
        0.20 * role_score +
        0.15 * exp_score +
        0.15 * text_sim_score
    )
    overall_score = max(0.0, min(100.0, round(overall_score, 1)))

    # 6. Recommendation Category
    if overall_score >= 75.0:
        recommendation = "Strong Alignment – Priority Candidate"
        recommendation_color = "#10b981"  # Emerald
    elif overall_score >= 55.0:
        recommendation = "Moderate Alignment – Potential Match"
        recommendation_color = "#f59e0b"  # Amber
    else:
        recommendation = "Low Alignment – Core Stack Gap"
        recommendation_color = "#ef4444"  # Red

    return {
        "overall_score": overall_score,
        "skill_match_score": round(skill_score, 1),
        "role_score": round(role_score, 1),
        "experience_score": round(exp_score, 1),
        "text_similarity_score": round(text_sim_score, 1),
        "matched_skills": sorted(matched_skills),
        "missing_skills": sorted(missing_skills),
        "jd_skills_required": sorted(jd_skills),
        "jd_required_exp": jd_min_exp,
        "recommendation": recommendation,
        "recommendation_color": recommendation_color,
        "disclaimer": ETHICAL_AI_DISCLAIMER,
    }


def rank_candidates_against_jd(candidates: List[Dict[str, Any]], jd_text: str) -> List[Dict[str, Any]]:
    """
    Ranks an entire candidate pool against a Job Description.
    Returns candidate list sorted by overall match score descending.
    """
    ranked = []
    for cand in candidates:
        resume_text = cand.get("raw_text", "")
        cand_skills = cand.get("skills", {}).get("all_skills", [])
        match_info = calculate_jd_match(resume_text, jd_text, cand_skills, candidate_data=cand)

        ranked.append({
            "candidate": cand,
            "name": cand.get("name", "Unknown"),
            "email": cand.get("email", "Not Found"),
            "headline": cand.get("executive_phrasing", {}).get("headline", cand.get("name", "Candidate")),
            "seniority": cand.get("executive_phrasing", {}).get("seniority", "Professional"),
            "overall_score": match_info["overall_score"],
            "skill_match_score": match_info["skill_match_score"],
            "role_score": match_info["role_score"],
            "matched_skills": match_info["matched_skills"],
            "missing_skills": match_info["missing_skills"],
            "recommendation": match_info["recommendation"],
            "recommendation_color": match_info["recommendation_color"],
            "match_details": match_info,
        })

    ranked.sort(key=lambda x: x["overall_score"], reverse=True)
    return ranked


def flatten_candidate_record(c: Dict[str, Any]) -> Dict[str, Any]:
    """Flattens a candidate dictionary for tabular display, CSV, and Excel exports."""
    skills_list = c.get("skills", {}).get("all_skills", [])
    skills_str = ", ".join(skills_list) if isinstance(skills_list, list) else str(skills_list)

    edu_dict = c.get("education", {})
    degree = edu_dict.get("degree", "Not Found") if isinstance(edu_dict, dict) else "Not Found"
    college = edu_dict.get("college", "Not Found") if isinstance(edu_dict, dict) else "Not Found"

    exp_dict = c.get("experience", {})
    years_exp = exp_dict.get("years_experience", "Not Found") if isinstance(exp_dict, dict) else "Not Found"
    roles = ", ".join(exp_dict.get("roles", [])) if isinstance(exp_dict, dict) else "Not Found"

    certs = c.get("certifications", [])
    certs_str = ", ".join(certs) if isinstance(certs, list) else str(certs)

    projects = c.get("projects", [])
    projects_str = " | ".join(projects) if isinstance(projects, list) else str(projects)

    missing = c.get("missing_fields", [])
    missing_str = ", ".join(missing) if isinstance(missing, list) else ""

    phrasing = c.get("executive_phrasing", {})
    headline = phrasing.get("headline", c.get("name", "Candidate"))
    seniority = phrasing.get("seniority", "Mid-Level Professional")

    return {
        "Candidate Name": c.get("name", "Not Found"),
        "Professional Headline": headline,
        "Seniority Level": seniority,
        "Email Address": c.get("email", "Not Found"),
        "Phone Number": c.get("phone", "Not Found"),
        "Location": c.get("location", "Not Found"),
        "Education": degree,
        "College / University": college,
        "Experience": years_exp,
        "Detected Roles": roles,
        "Skills Count": len(skills_list),
        "Technical Skills": skills_str,
        "Certifications": certs_str,
        "Projects": projects_str,
        "LinkedIn": c.get("linkedin", "Not Found"),
        "GitHub": c.get("github", "Not Found"),
        "Completeness (%)": c.get("completeness_score", 0.0),
        "Missing Fields": missing_str,
        "Filename": c.get("file_name", ""),
        "Last Updated": c.get("updated_at", ""),
    }


def candidates_to_dataframe(candidates: List[Dict[str, Any]]) -> pd.DataFrame:
    if not candidates:
        return pd.DataFrame()
    return pd.DataFrame([flatten_candidate_record(c) for c in candidates])


def export_to_csv(candidates: List[Dict[str, Any]]) -> bytes:
    df = candidates_to_dataframe(candidates)
    return df.to_csv(index=False).encode("utf-8")


def export_to_excel(candidates: List[Dict[str, Any]]) -> bytes:
    df = candidates_to_dataframe(candidates)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Candidates")
    return output.getvalue()

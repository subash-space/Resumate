"""
extractor.py - High-Performance Resume Parsing, Segmentation & Executive Phrasing Engine
Part of RESUMATE – AI-Powered Resume Parser

Features:
- Pre-compiled regular expressions for ultra-fast processing
- Intelligent document section segmentation (Summary, Experience, Education, Skills, Projects)
- Executive Candidate Phrasing Engine:
    * Recruiter-ready Headline
    * Executive Profile Synopsis
    * Core Value Proposition & Strengths
    * Career Seniority Assessment (Entry, Mid, Senior, Lead/Principal)
    * Resume Phrasing & Improvement Recommendations
- Objective field extraction with strict 'Not Found' handling (zero hallucinated data)
"""

import re
from typing import Dict, Any, List, Optional, Tuple
from skills import extract_skills

# ============================================================================
# PRE-COMPILED REGEX PATTERNS
# ============================================================================
RE_EMAIL = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", re.IGNORECASE)

RE_PHONES = [
    re.compile(r"(?:(?:\+91|0)[-.\s]?)?[6789]\d{9}\b"),
    re.compile(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"),
    re.compile(r"\b\d{5}[-.\s]?\d{5}\b"),
    re.compile(r"\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b"),
]

RE_LINKEDIN = re.compile(r"(?:https?:\/\/)?(?:www\.)?linkedin\.com\/(?:in|profile)\/([a-zA-Z0-9_-]+)\/?", re.IGNORECASE)
RE_GITHUB = re.compile(r"(?:https?:\/\/)?(?:www\.)?github\.com\/([a-zA-Z0-9_-]+)\/?", re.IGNORECASE)

RE_NAME_EXPLICIT = re.compile(r"(?:name|candidate name)\s*:\s*([A-Za-z\s.'-]+)", re.IGNORECASE)

RE_EXP_EXPLICIT = re.compile(r"(\b\d{1,2}(?:\.\d+)?\+?\s*(?:years?|yrs?)(?:\s+of)?(?:\s+experience)?\b)", re.IGNORECASE)
RE_YEAR_RANGES = re.compile(r"\b(20\d{2}|19\d{2})\s*[-–—to]\s*(20\d{2}|present|current)\b", re.IGNORECASE)

RE_SECTION_EXPERIENCE = re.compile(r"(?:WORK\s+EXPERIENCE|PROFESSIONAL\s+EXPERIENCE|EXPERIENCE|EMPLOYMENT\s+HISTORY)([\s\S]*?)(?:EDUCATION|PROJECTS|SKILLS|CERTIFICATIONS|ACHIEVEMENTS|$)", re.IGNORECASE)
RE_SECTION_EDUCATION = re.compile(r"(?:EDUCATION|ACADEMIC\s+BACKGROUND|QUALIFICATIONS)([\s\S]*?)(?:WORK|EXPERIENCE|PROJECTS|SKILLS|CERTIFICATIONS|$)", re.IGNORECASE)
RE_SECTION_PROJECTS = re.compile(r"(?:ACADEMIC\s+PROJECTS|KEY\s+PROJECTS|PERSONAL\s+PROJECTS|PROJECTS)([\s\S]*?)(?:EDUCATION|EXPERIENCE|SKILLS|CERTIFICATIONS|ACHIEVEMENTS|$)", re.IGNORECASE)
RE_SECTION_CERTS = re.compile(r"(?:CERTIFICATIONS|CERTIFICATES|LICENSES)([\s\S]*?)(?:EDUCATION|PROJECTS|SKILLS|EXPERIENCE|$)", re.IGNORECASE)

DEGREE_COMPILED = [
    (re.compile(r"\bb\.?tech(?:nology)?\b", re.IGNORECASE), "B.Tech (Bachelor of Technology)"),
    (re.compile(r"\bm\.?tech(?:nology)?\b", re.IGNORECASE), "M.Tech (Master of Technology)"),
    (re.compile(r"\bb\.?e\.?\b(?:\s*\(?[a-z\s]+\)?)?", re.IGNORECASE), "B.E. (Bachelor of Engineering)"),
    (re.compile(r"\bm\.?s\.?c?(?:ience)?\b|\bm\.?s\.?\b(?:\s+in\s+[a-zA-Z\s]+)?", re.IGNORECASE), "M.S. (Master of Science)"),
    (re.compile(r"\bb\.?s\.?c?(?:ience)?\b|\bb\.?s\.?\b(?:\s+in\s+[a-zA-Z\s]+)?", re.IGNORECASE), "B.S. (Bachelor of Science)"),
    (re.compile(r"\bbachelor(?:'s)?(?:\s+of\s+[a-zA-Z\s]+)?\b", re.IGNORECASE), "Bachelor's Degree"),
    (re.compile(r"\bmaster(?:'s)?(?:\s+of\s+[a-zA-Z\s]+)?\b", re.IGNORECASE), "Master's Degree"),
    (re.compile(r"\bph\.?d\.?\b|\bdoctor(?:ate)?\s+of\s+[a-zA-Z\s]+\b", re.IGNORECASE), "Ph.D."),
    (re.compile(r"\bmba\b", re.IGNORECASE), "MBA (Master of Business Administration)"),
    (re.compile(r"\bmca\b", re.IGNORECASE), "MCA (Master of Computer Applications)"),
    (re.compile(r"\bbca\b", re.IGNORECASE), "BCA (Bachelor of Computer Applications)"),
]

COLLEGE_COMPILED = [
    re.compile(r"university", re.IGNORECASE),
    re.compile(r"institute", re.IGNORECASE),
    re.compile(r"college", re.IGNORECASE),
    re.compile(r"school\s+of\s+[a-zA-Z\s]+", re.IGNORECASE),
    re.compile(r"\biit\b|\bnit\b|\bbits\b|\biiit\b", re.IGNORECASE),
    re.compile(r"polytechnic|academy", re.IGNORECASE),
]

ROLE_COMPILED = [
    re.compile(r"\b(?:Senior|Junior|Lead|Principal|Associate|Staff)?\s*(?:Software|Data|Backend|Frontend|Full[- ]?Stack|Machine\s+Learning|DevOps|Cloud|QA|Systems|AI)\s+(?:Engineer|Developer|Scientist|Architect|Analyst)\b", re.IGNORECASE),
    re.compile(r"\b(?:Project\s+Manager|Product\s+Manager|Scrum\s+Master|Tech\s+Lead|Team\s+Lead|Engineering\s+Manager)\b", re.IGNORECASE),
]

CERT_COMPILED = [
    re.compile(r"\b(?:AWS\s+Certified(?:\s+[A-Za-z\s]+)?)\b", re.IGNORECASE),
    re.compile(r"\b(?:Microsoft\s+Certified(?:\s+[A-Za-z\s]+)?)\b", re.IGNORECASE),
    re.compile(r"\b(?:Google\s+Cloud\s+Certified(?:\s+[A-Za-z\s]+)?)\b", re.IGNORECASE),
    re.compile(r"\b(?:Certified\s+Kubernetes\s+(?:Administrator|Application\s+Developer)|CKA|CKAD)\b", re.IGNORECASE),
    re.compile(r"\b(?:PMP|Project\s+Management\s+Professional)\b", re.IGNORECASE),
    re.compile(r"\b(?:Scrum\s+Master|CSM|PSM\s*I)\b", re.IGNORECASE),
    re.compile(r"\b(?:TensorFlow\s+Developer\s+Certificate)\b", re.IGNORECASE),
    re.compile(r"\b(?:Coursera|Udemy|edX)\s*:\s*([A-Za-z0-9\s-]+)\b", re.IGNORECASE),
]

NAME_BLACKLIST = {
    "resume", "curriculum", "vitae", "cv", "profile", "summary", "contact",
    "personal", "details", "page", "portfolio", "application", "biodata",
    "fresher", "developer", "engineer", "designer", "manager", "lead",
    "phone", "email", "address", "skills", "experience", "education",
    "objective", "overview", "professional", "career", "about"
}


# ============================================================================
# EXTRACTION FUNCTIONS
# ============================================================================
def extract_email(text: str) -> str:
    matches = RE_EMAIL.findall(text)
    return matches[0].strip(".") if matches else "Not Found"


def extract_phone(text: str) -> str:
    for pat in RE_PHONES:
        matches = pat.findall(text)
        for match in matches:
            digits_only = re.sub(r"\D", "", match)
            if 10 <= len(digits_only) <= 15:
                return match.strip()
    return "Not Found"


def extract_linkedin(text: str) -> str:
    match = RE_LINKEDIN.search(text)
    if match:
        url = match.group(0).strip()
        return url if url.startswith("http") else "https://" + url
    return "Not Found"


def extract_github(text: str) -> str:
    match = RE_GITHUB.search(text)
    if match:
        url = match.group(0).strip()
        handle = match.group(1).lower()
        if handle not in {"features", "topics", "collections", "trending"}:
            return url if url.startswith("http") else "https://" + url
    return "Not Found"


def extract_candidate_name(text: str) -> str:
    explicit = RE_NAME_EXPLICIT.search(text)
    if explicit:
        cand = explicit.group(1).strip()
        if 2 <= len(cand.split()) <= 4:
            return cand.title()

    lines = [line.strip() for line in text.split("\n") if line.strip()]
    for line in lines[:10]:
        if "@" in line or "http" in line or "www." in line or re.search(r"\d{5,}", line):
            continue
        cleaned = re.sub(r"[^A-Za-z\s.'-]", "", line).strip()
        words = cleaned.split()
        if 2 <= len(words) <= 4:
            if not any(w.lower() in NAME_BLACKLIST for w in words):
                return cleaned.title()
    return "Not Found"


def extract_location(text: str) -> str:
    label_match = re.search(r"(?:location|address|residence|city)\s*:\s*([A-Za-z0-9\s,.-]+)", text, re.IGNORECASE)
    if label_match:
        loc = label_match.group(1).split("\n")[0].strip()
        if 3 <= len(loc) <= 60:
            return loc

    patterns = [
        re.compile(r"\b([A-Z][a-zA-Z\s]+,\s*[A-Z]{2}\b(?:\s+\d{5})?)"),
        re.compile(r"\b([A-Z][a-zA-Z]+,\s*(?:India|USA|United States|UK|United Kingdom|Canada|Germany|Australia|Singapore))\b"),
        re.compile(r"\b([A-Z][a-zA-Z]+,\s*[A-Z][a-zA-Z]+(?:\s*,\s*[A-Z][a-zA-Z]+)?)\b"),
    ]
    header = "\n".join([line for line in text.split("\n")[:20] if "@" not in line])
    for pat in patterns:
        m = pat.search(header)
        if m:
            candidate_loc = m.group(1).strip()
            if not any(term in candidate_loc.lower() for term in NAME_BLACKLIST):
                return candidate_loc
    return "Not Found"


def extract_education(text: str) -> Dict[str, str]:
    degree_found = "Not Found"
    college_found = "Not Found"

    for regex_obj, degree_name in DEGREE_COMPILED:
        if regex_obj.search(text):
            degree_found = degree_name
            break

    lines = text.split("\n")
    for line in lines:
        cleaned_line = line.strip()
        for kw_regex in COLLEGE_COMPILED:
            if kw_regex.search(cleaned_line):
                cleaned = re.sub(r"^[•\-\*\|]\s*", "", cleaned_line)
                if len(cleaned) <= 100:
                    college_found = cleaned
                    break
        if college_found != "Not Found":
            break

    return {"degree": degree_found, "college": college_found}


def extract_work_experience(text: str) -> Dict[str, Any]:
    years_exp = "Not Found"
    match = RE_EXP_EXPLICIT.search(text)
    if match:
        years_exp = match.group(1).strip()

    experience_section = ""
    section_match = RE_SECTION_EXPERIENCE.search(text)
    if section_match:
        experience_section = section_match.group(1).strip()

    if years_exp == "Not Found" and experience_section:
        year_ranges = RE_YEAR_RANGES.findall(experience_section)
        total_months = 0
        current_year = 2026
        for start, end in year_ranges:
            start_yr = int(start)
            end_yr = current_year if end.lower() in ["present", "current"] else int(end)
            if end_yr >= start_yr:
                total_months += (end_yr - start_yr) * 12
        if total_months > 0:
            calculated_years = round(total_months / 12, 1)
            years_exp = f"{calculated_years} years (calculated)"

    detected_roles = set()
    for pat in ROLE_COMPILED:
        for r_match in pat.findall(text):
            detected_roles.add(r_match.strip().title())

    summary = "Not Found"
    if experience_section:
        summary_lines = [l.strip() for l in experience_section.split("\n") if l.strip() and not l.startswith("•")]
        if summary_lines:
            summary = " | ".join(summary_lines[:3])

    return {
        "years_experience": years_exp,
        "roles": sorted(list(detected_roles)),
        "summary": summary if summary != "Not Found" else "Experience details available in resume body.",
    }


def extract_certifications(text: str) -> List[str]:
    certs = []
    for pat in CERT_COMPILED:
        for m in pat.findall(text):
            clean_m = m if isinstance(m, str) else m[0]
            if clean_m.strip():
                certs.append(clean_m.strip().title())

    cert_section = RE_SECTION_CERTS.search(text)
    if cert_section:
        lines = [l.strip("-*• ") for l in cert_section.group(1).split("\n") if l.strip()]
        for l in lines[:5]:
            if 5 <= len(l) <= 80 and not any(l.lower() in c.lower() for c in certs):
                certs.append(l.strip())

    return sorted(list(set(certs))) if certs else ["Not Found"]


def extract_projects(text: str) -> List[str]:
    projects = []
    project_section = RE_SECTION_PROJECTS.search(text)
    if project_section:
        lines = project_section.group(1).split("\n")
        for line in lines:
            line_str = line.strip()
            if (line_str.startswith("- ") or line_str.startswith("• ") or line_str.startswith("* ")) and len(line_str) <= 120:
                clean_title = re.sub(r"^[•\-\*]\s*", "", line_str)
                if len(clean_title) >= 5:
                    projects.append(clean_title)
            elif 5 <= len(line_str) <= 80 and not line_str.endswith("."):
                projects.append(line_str)

    if projects:
        unique_projects = []
        for p in projects:
            if not any(p.lower() == existing.lower() for existing in unique_projects):
                unique_projects.append(p)
        return unique_projects[:5]

    return ["Not Found"]


# ============================================================================
# EXECUTIVE RESUME PHRASING & RECRUITER NARRATIVE GENERATOR
# ============================================================================
def generate_executive_phrasing(candidate: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generates intelligent, recruiter-ready candidate phrasing:
    - Professional Headline
    - Executive Narrative Summary
    - Core Value Proposition (Key Strengths)
    - Seniority Level
    - Resume Phrasing Recommendations for Candidate
    """
    name = candidate.get("name", "Candidate")
    exp_str = candidate.get("experience", {}).get("years_experience", "Not Found")
    skills = candidate.get("skills", {}).get("all_skills", [])
    primary_domain = candidate.get("skills", {}).get("primary_domain", "Software Engineering")
    roles = candidate.get("experience", {}).get("roles", [])
    degree = candidate.get("education", {}).get("degree", "Not Found")
    college = candidate.get("education", {}).get("college", "Not Found")

    # Seniority calculation
    seniority = "Mid-Level Professional"
    exp_num = 0.0
    num_match = re.search(r"(\d+(?:\.\d+)?)", exp_str)
    if num_match:
        exp_num = float(num_match.group(1))

    if exp_num >= 7.0 or any("lead" in r.lower() or "principal" in r.lower() for r in roles):
        seniority = "Lead / Principal Specialist"
    elif exp_num >= 4.0 or any("senior" in r.lower() for r in roles):
        seniority = "Senior Professional"
    elif exp_num >= 1.5:
        seniority = "Mid-Level Engineer"
    else:
        seniority = "Associate / Early Career"

    primary_role = roles[0] if roles else f"{primary_domain} Specialist"

    # 1. Headline Phrasing
    headline = f"{primary_role} • {seniority}"
    if exp_str != "Not Found":
        headline += f" ({exp_str})"
    if degree != "Not Found":
        degree_short = degree.split("(")[0].strip()
        headline += f" | {degree_short}"

    # 2. Executive Synopsis Phrasing
    top_3_skills = ", ".join(skills[:3]) if skills else "modern technology stacks"
    synopsis = (
        f"{name} is an accomplished {primary_role.lower()} with {exp_str if exp_str != 'Not Found' else 'hands-on industry background'}. "
        f"Demonstrates specialized technical expertise in {top_3_skills}, with primary focus in {primary_domain}."
    )
    if college != "Not Found":
        synopsis += f" Formally educated at {college}."

    # 3. Key Strengths Phrasing
    strengths = []
    if len(skills) >= 15:
        strengths.append(f"Broad technical versatility across {len(skills)} verified tools and frameworks.")
    elif len(skills) > 0:
        strengths.append(f"Solid foundation across {len(skills)} core technical competencies.")

    strengths.append(f"Primary technical concentration in {primary_domain}.")

    if candidate.get("certifications") != ["Not Found"]:
        certs_count = len(candidate.get("certifications", []))
        strengths.append(f"Holds {certs_count} recognized industry credential(s) / certification(s).")

    if candidate.get("github") != "Not Found" or candidate.get("linkedin") != "Not Found":
        strengths.append("Verified public technical presence (GitHub / LinkedIn profiles provided).")

    # 4. Resume Phrasing Recommendations for the Candidate
    phrasing_tips = []
    if candidate.get("experience", {}).get("years_experience") == "Not Found":
        phrasing_tips.append("Explicitly state total years of professional experience in your summary section.")
    if candidate.get("github") == "Not Found":
        phrasing_tips.append("Include a link to your active GitHub or online portfolio to showcase live code.")
    if candidate.get("certifications") == ["Not Found"]:
        phrasing_tips.append("Highlight cloud or vendor certifications (e.g. AWS, CKA, Terraform) to boost recruiter screening score.")
    if candidate.get("projects") == ["Not Found"]:
        phrasing_tips.append("Use bulleted accomplishment phrases with quantifiable metrics (e.g., 'Reduced API response time by 40%').")

    if not phrasing_tips:
        phrasing_tips.append("Resume phrasing is crisp, well-structured, and easy for ATS parsers to index.")

    return {
        "headline": headline,
        "synopsis": synopsis,
        "seniority": seniority,
        "strengths": strengths,
        "phrasing_tips": phrasing_tips,
    }


def extract_candidate_data(raw_text: str, file_name: str) -> Dict[str, Any]:
    """
    Master extraction and phrasing pipeline.
    """
    name = extract_candidate_name(raw_text)
    email = extract_email(raw_text)
    phone = extract_phone(raw_text)
    location = extract_location(raw_text)
    linkedin = extract_linkedin(raw_text)
    github = extract_github(raw_text)

    edu_info = extract_education(raw_text)
    skills_data = extract_skills(raw_text)
    prog_languages = skills_data.get("categorized_skills", {}).get("Programming Languages", [])
    experience = extract_work_experience(raw_text)
    projects = extract_projects(raw_text)
    certifications = extract_certifications(raw_text)

    key_fields = {
        "Candidate Name": name,
        "Email Address": email,
        "Phone Number": phone,
        "Location": location,
        "Education / Degree": edu_info["degree"],
        "College / University": edu_info["college"],
        "Technical Skills": "Found" if skills_data["total_skills_count"] > 0 else "Not Found",
        "LinkedIn Profile": linkedin,
        "GitHub Profile": github,
        "Work Experience": experience["years_experience"],
        "Projects": "Found" if projects != ["Not Found"] else "Not Found",
        "Certifications": "Found" if certifications != ["Not Found"] else "Not Found",
    }

    missing_fields = [k for k, v in key_fields.items() if v == "Not Found"]
    total_fields = len(key_fields)
    completed_fields = total_fields - len(missing_fields)
    completeness_score = round((completed_fields / total_fields) * 100, 1)

    candidate_profile = {
        "file_name": file_name,
        "name": name,
        "email": email,
        "phone": phone,
        "location": location,
        "linkedin": linkedin,
        "github": github,
        "education": edu_info,
        "skills": skills_data,
        "programming_languages": prog_languages,
        "experience": experience,
        "projects": projects,
        "certifications": certifications,
        "missing_fields": missing_fields,
        "completeness_score": completeness_score,
        "raw_text": raw_text,
    }

    # Generate Executive Phrasing & Recruiter Narrative
    candidate_profile["executive_phrasing"] = generate_executive_phrasing(candidate_profile)
    candidate_profile["summary"] = candidate_profile["executive_phrasing"]["synopsis"]

    return candidate_profile

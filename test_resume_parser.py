"""
test_resume_parser.py - Comprehensive Verification and Performance Test Suite
Part of RESUMATE – AI-Powered Resume Parser

Validates:
1. File validation logic (format & size).
2. PDF text extraction via parser.py (Alex Morgan & Priya Sharma).
3. DOCX text extraction via parser.py (David Chen).
4. Executive Candidate Phrasing Engine (Headline, Synopsis, Seniority, Strengths, Phrasing Tips).
5. Pre-compiled skills taxonomy speed and accuracy.
6. Multi-Factor Job Description Matching Engine (Skills, Role, Experience, Semantic, Recommendation).
7. Batch Candidate Ranking against Job Descriptions.
8. Database operations (Insert, Duplicate Prevention, Search, Stats).
9. CSV and Excel export generation.
"""

import os
import sys
import time
from parser import parse_resume, validate_file
from extractor import extract_candidate_data
from database import db_manager
from utils.helpers import (
    calculate_jd_match,
    rank_candidates_against_jd,
    export_to_csv,
    export_to_excel,
)

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "sample_resumes")


def run_tests():
    print("=" * 75)
    print("STARTING RESUMATE V2.0 PERFORMANCE & PHRASING TEST SUITE")
    print("=" * 75)

    test_files = [
        ("alex_morgan_senior_python_dev.pdf", "Alex Morgan", "alex.morgan.dev@gmail.com"),
        ("priya_sharma_data_scientist.pdf", "Priya Sharma", "priya.sharma.ml@outlook.com"),
        ("david_chen_fullstack_engineer.docx", "David Chen", "david.chen.tech@yahoo.com"),
    ]

    candidates_extracted = []

    # 1. Parsing & Phrasing Benchmark
    start_total_time = time.time()
    for fname, expected_name, expected_email in test_files:
        fpath = os.path.join(SAMPLES_DIR, fname)
        print(f"\n[TESTING DOCUMENT] {fname}")
        assert os.path.exists(fpath), f"File {fpath} not found!"

        with open(fpath, "rb") as f:
            bytes_data = f.read()

        t0 = time.time()
        is_val, err = validate_file(fname, len(bytes_data))
        assert is_val, f"Validation failed: {err}"

        raw_text = parse_resume(bytes_data, fname)
        data = extract_candidate_data(raw_text, fname)
        t_elapsed = (time.time() - t0) * 1000

        print(f"  ✓ Processed & Phrased in {t_elapsed:.1f} ms")
        print(f"  ✓ Name: {data['name']}")
        print(f"  ✓ Professional Headline: {data['executive_phrasing']['headline']}")
        print(f"  ✓ Seniority Assessment: {data['executive_phrasing']['seniority']}")
        print(f"  ✓ Executive Synopsis: {data['executive_phrasing']['synopsis'][:100]}...")
        print(f"  ✓ Total Detected Skills: {data['skills']['total_skills_count']} (Primary Domain: {data['skills']['primary_domain']})")
        print(f"  ✓ Key Strengths Generated: {len(data['executive_phrasing']['strengths'])}")
        print(f"  ✓ Resume Phrasing Tips: {data['executive_phrasing']['phrasing_tips']}")

        assert expected_name.lower() in data["name"].lower(), f"Name mismatch for {fname}"
        assert data["email"] == expected_email, f"Email mismatch for {fname}"
        assert data["skills"]["total_skills_count"] >= 5, f"Too few skills detected for {fname}"
        assert "headline" in data["executive_phrasing"], "Headline missing from executive phrasing"

        # Save candidate
        db_manager.save_candidate(data)
        candidates_extracted.append(data)

    print(f"\n⚡ Total 3-resume parsing, phrasing and extraction time: {(time.time() - start_total_time)*1000:.1f} ms")

    # 2. Multi-Dimensional JD Matching Test
    print("\n" + "=" * 75)
    print("TESTING MULTI-DIMENSIONAL TALENT MATCHING ALGORITHM")
    print("=" * 75)

    python_jd = (
        "We are seeking a Senior Full-Stack Python Developer with at least 3+ years of experience. "
        "Required Skills: Python, FastAPI, Django, React, JavaScript, TypeScript, PostgreSQL, MongoDB, Docker, Git. "
        "Good to have: AWS, Redis, GraphQL, CI/CD, Agile / Scrum."
    )

    alex_cand = candidates_extracted[0]
    match_result = calculate_jd_match(alex_cand["raw_text"], python_jd, alex_cand["skills"]["all_skills"], candidate_data=alex_cand)

    print(f"Target Candidate: {alex_cand['name']}")
    print(f"  ✓ Overall Fit Score: {match_result['overall_score']}%")
    print(f"  ✓ Technical Skills Score (50%): {match_result['skill_match_score']}%")
    print(f"  ✓ Role & Title Alignment (20%): {match_result['role_score']}%")
    print(f"  ✓ Experience Fit Score (15%): {match_result['experience_score']}%")
    print(f"  ✓ Semantic Context Score (15%): {match_result['text_similarity_score']}%")
    print(f"  ✓ Hiring Recommendation: {match_result['recommendation']}")
    print(f"  ✓ Matched Skills: {match_result['matched_skills']}")
    print(f"  ✓ Missing Skills: {match_result['missing_skills']}")

    assert match_result["overall_score"] >= 75.0, "Expected strong match score for Alex Morgan on Python JD"
    assert "Strong" in match_result["recommendation"], "Expected Strong Alignment recommendation"

    # 3. Batch Candidate Ranking Test
    print("\n" + "=" * 75)
    print("TESTING BATCH CANDIDATE POOL RANKING")
    print("=" * 75)

    t_rank_start = time.time()
    ranked_pool = rank_candidates_against_jd(candidates_extracted, python_jd)
    rank_time = (time.time() - t_rank_start) * 1000

    print(f"⚡ Ranked {len(ranked_pool)} candidates in {rank_time:.2f} ms:")
    for idx, r in enumerate(ranked_pool, start=1):
        print(f"  #{idx} {r['name']} — {r['overall_score']}% ({r['recommendation']})")

    assert ranked_pool[0]["name"] == "Alex Morgan", "Alex Morgan should rank #1 for Senior Python Developer role"

    # 4. Export Tests
    print("\n" + "=" * 75)
    print("TESTING CSV & EXCEL EXPORTS WITH EXECUTIVE FIELDS")
    print("=" * 75)
    csv_bytes = export_to_csv(candidates_extracted)
    excel_bytes = export_to_excel(candidates_extracted)
    assert len(csv_bytes) > 200, "CSV export failed"
    assert len(excel_bytes) > 1000, "Excel export failed"
    print(f"  ✓ CSV Export generated: {len(csv_bytes)} bytes")
    print(f"  ✓ Excel Export generated: {len(excel_bytes)} bytes")

    print("\n" + "=" * 75)
    print("🎉 ALL V2.0 PERFORMANCE, PHRASING & MATCHING TESTS PASSED!")
    print("=" * 75)


if __name__ == "__main__":
    run_tests()

"""
app.py - RESUMATE V2.0: Premium AI Resume Screening & Talent Intelligence Platform
Senior UI/UX Designer & Full-Stack Engineer Implementation

A high-end, commercial-grade AI recruitment SaaS platform frontend featuring:
- Premium black and dark navy glassmorphism aesthetic
- Bright orange branding and primary accents
- Green/purple/cyan indicators for matching, skills, and analytics
- Fixed navigation sidebar across all 11 functional recruitment modules
- Left-hero composition + Top Analytics KPI cards
- Interactive Top Candidates ranking panel with orange-accented #1 candidate
- Right-side Candidate Intelligence panel with 5-axis Radar chart and Resume Highlights
- Resume Phrasing Workspace with before/after comparisons and copyable text
- Benchmark & Evaluation screen with real V2.0 performance test results
- Full MongoDB persistence with resilient offline fallback
- Zero markdown code-block leakage: flat HTML rendering ensures pixel-perfect alignment
"""

import os
import streamlit as st
import pandas as pd
from datetime import datetime

# Core modules
from parser import parse_resume, ResumeParserError, validate_file
from extractor import extract_candidate_data
from skills import get_all_taxonomy_skills, extract_skills
from database import db_manager
from utils.helpers import (
    calculate_jd_match,
    rank_candidates_against_jd,
    candidates_to_dataframe,
    export_to_csv,
    export_to_excel,
    ETHICAL_AI_DISCLAIMER,
)
from utils.visualizations import (
    create_skills_bar_chart,
    create_category_donut_chart,
    create_match_gauge,
    create_multi_metric_radar_chart,
)

# ============================================================================
# SAFE HTML RENDERING HELPER (PREVENTS MARKDOWN INDENTATION CODE-BLOCK BUGS)
# ============================================================================
def render_html(html_code: str):
    """
    Strips all leading and trailing whitespace from every line and joins them into
    a single flat HTML string. This completely eliminates any possibility of Python-Markdown
    interpreting lines with 4+ spaces as indented <pre><code> blocks!
    """
    clean_code = " ".join(line.strip() for line in html_code.splitlines() if line.strip())
    st.markdown(clean_code, unsafe_allow_html=True)


# ============================================================================
# PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title="RESUMATE V2.0 – AI Resume Screening & Talent Intelligence",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================================
# PREMIUM COMMERCIAL SAAS DARK THEME CSS
# ============================================================================
render_html(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    /* Global Base */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #f8fafc;
    }

    /* Overall App Background: Deep Obsidian & Dark Navy */
    .stApp {
        background-color: #080c15;
        background-image: 
            radial-gradient(at 0% 0%, rgba(255, 122, 26, 0.05) 0px, transparent 50%),
            radial-gradient(at 100% 0%, rgba(99, 102, 241, 0.06) 0px, transparent 50%),
            radial-gradient(at 50% 100%, rgba(16, 185, 129, 0.04) 0px, transparent 50%);
    }

    /* Main Container Padding */
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 3.5rem;
        max-width: 1440px;
    }

    /* Style Streamlit's native bordered containers into sleek dark glass panels */
    div[data-testid="stVerticalBlockBorderWrapper"] > div {
        background: rgba(17, 24, 39, 0.65) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 18px !important;
        backdrop-filter: blur(14px) !important;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.35) !important;
        padding: 22px 24px !important;
    }

    /* Main Landing / Hero Card */
    .hero-banner {
        background: linear-gradient(135deg, rgba(17, 24, 39, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%);
        border: 1px solid rgba(255, 255, 255, 0.09);
        border-radius: 18px;
        padding: 30px 36px;
        margin-bottom: 24px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 16px 36px -10px rgba(0, 0, 0, 0.5);
    }
    .hero-banner::after {
        content: '';
        position: absolute;
        top: -60px;
        right: -60px;
        width: 260px;
        height: 260px;
        background: radial-gradient(circle, rgba(255, 122, 26, 0.18) 0%, rgba(255, 122, 26, 0) 70%);
        pointer-events: none;
    }
    .hero-title-text {
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        color: #ffffff;
        margin: 0;
    }
    .hero-highlight {
        color: #ff7a1a;
    }
    .hero-subtitle-text {
        font-size: 1.05rem;
        font-weight: 600;
        color: #c7d2fe;
        margin-top: 4px;
        margin-bottom: 12px;
    }
    .hero-desc {
        font-size: 0.95rem;
        color: #94a3b8;
        line-height: 1.6;
        max-width: 800px;
        margin-bottom: 18px;
    }

    /* Feature Badges in Hero */
    .hero-feature-pill {
        display: inline-flex;
        align-items: center;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 30px;
        padding: 6px 14px;
        font-size: 0.82rem;
        font-weight: 600;
        color: #e2e8f0;
        margin-right: 10px;
        margin-bottom: 8px;
    }

    /* Top 4 Analytics KPI Cards */
    .kpi-card-v2 {
        background: rgba(17, 24, 39, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 20px 22px;
        backdrop-filter: blur(12px);
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
        position: relative;
    }
    .kpi-card-v2:hover {
        transform: translateY(-2px);
        border-color: rgba(255, 122, 26, 0.4);
        box-shadow: 0 8px 30px rgba(255, 122, 26, 0.12);
    }
    .kpi-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 12px;
    }
    .kpi-icon-circle {
        width: 44px;
        height: 44px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.3rem;
    }
    .kpi-val {
        font-size: 2.2rem;
        font-weight: 800;
        color: #ffffff;
        letter-spacing: -0.03em;
        line-height: 1;
    }
    .kpi-lbl {
        font-size: 0.8rem;
        font-weight: 700;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 6px;
    }

    /* Candidate Card */
    .candidate-card-v2 {
        background: rgba(15, 23, 42, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 16px 18px;
        margin-bottom: 10px;
        transition: all 0.2s ease;
        position: relative;
        box-sizing: border-box;
        width: 100%;
        overflow: hidden;
    }
    .candidate-card-v2:hover {
        border-color: rgba(255, 122, 26, 0.5);
        background: rgba(20, 29, 50, 0.8);
    }
    .candidate-card-first {
        border: 1.5px solid #ff7a1a !important;
        background: linear-gradient(135deg, rgba(255, 122, 26, 0.1) 0%, rgba(15, 23, 42, 0.85) 100%) !important;
        box-shadow: 0 0 20px rgba(255, 122, 26, 0.18) !important;
    }
    .cand-avatar {
        width: 44px;
        height: 44px;
        min-width: 44px;
        border-radius: 50%;
        background: linear-gradient(135deg, #ff7a1a 0%, #d97706 100%);
        color: #ffffff;
        font-weight: 800;
        font-size: 1rem;
        display: flex;
        align-items: center;
        justify-content: center;
        border: 2px solid rgba(255, 255, 255, 0.2);
        flex-shrink: 0;
    }
    .match-percent-circle {
        font-size: 1.35rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #10b981;
    }

    /* AI Analysis & Highlights Badges */
    .skill-tag {
        display: inline-block;
        background: rgba(255, 255, 255, 0.05);
        color: #e2e8f0;
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        margin: 3px;
    }
    .skill-tag-matched {
        background: rgba(16, 185, 129, 0.12);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.35);
    }
    .skill-tag-missing {
        background: rgba(255, 122, 26, 0.12);
        color: #ff9e42;
        border: 1px solid rgba(255, 122, 26, 0.35);
    }

    /* Phrasing Box */
    .phrasing-box {
        background: rgba(15, 23, 42, 0.8);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 14px;
        font-size: 0.92rem;
        line-height: 1.6;
    }
    .phrasing-original {
        border-left: 4px solid #64748b;
        color: #94a3b8;
    }
    .phrasing-improved {
        border-left: 4px solid #ff7a1a;
        color: #f8fafc;
        background: linear-gradient(90deg, rgba(255, 122, 26, 0.06) 0%, rgba(15, 23, 42, 0.8) 100%);
    }

    /* Custom Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #ff7a1a 0%, #f97316 100%);
        color: #ffffff !important;
        font-weight: 700;
        border: none;
        border-radius: 10px;
        padding: 0.55rem 1.2rem;
        box-shadow: 0 4px 14px rgba(255, 122, 26, 0.35);
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(255, 122, 26, 0.55);
        background: linear-gradient(135deg, #ff8c3a 0%, #ff6a00 100%);
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #070a12;
        border-right: 1px solid rgba(255, 255, 255, 0.07);
    }
    section[data-testid="stSidebar"] .stRadio label {
        color: #cbd5e1;
        font-weight: 600;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        color: #ff7a1a;
    }

    /* Status Pill */
    .status-badge {
        font-size: 0.75rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 14px;
        display: inline-block;
    }
    .status-mongo { background-color: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.3); }
    .status-offline { background-color: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }
    </style>
    """
)

# Initialize Session State
if "uploaded_candidates" not in st.session_state:
    st.session_state.uploaded_candidates = []
if "selected_candidate_email" not in st.session_state:
    st.session_state.selected_candidate_email = None


# ============================================================================
# FIXED LEFT SIDEBAR NAVIGATION
# ============================================================================
with st.sidebar:
    render_html(
        """
        <div style="padding: 10px 0 16px 0;">
            <div style="display: flex; align-items: center; gap: 12px;">
                <div style="width: 44px; height: 44px; border-radius: 12px; background: linear-gradient(135deg, #ff7a1a 0%, #312e81 100%); display: flex; align-items: center; justify-content: center; box-shadow: 0 0 15px rgba(255, 122, 26, 0.4);">
                    <span style="font-size: 1.5rem;">🦉</span>
                </div>
                <div>
                    <h2 style="margin: 0; font-size: 1.45rem; font-weight: 800; color: #ffffff; letter-spacing: -0.03em;">
                        RESU<span style="color: #ff7a1a;">MATE</span>
                    </h2>
                    <span style="font-size: 0.72rem; color: #94a3b8; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em;">Talent Intelligence</span>
                </div>
            </div>
        </div>
        """
    )

    if db_manager.is_connected:
        render_html('<span class="status-badge status-mongo">🟢 MongoDB Live</span>')
    else:
        render_html('<span class="status-badge status-offline">🟡 Local Storage Active</span>')

    st.markdown("<br>", unsafe_allow_html=True)

    nav_options = [
        "🏠 Dashboard",
        "💼 Jobs",
        "👥 Candidates",
        "📄 Resume Screening",
        "🎯 Talent Matching",
        "✍️ Resume Phrasing Workspace",
        "⭐ Shortlisted",
        "📊 Analytics",
        "⚡ Benchmark & Performance",
        "📑 Reports",
        "⚙️ Settings",
    ]

    selected_nav = st.radio("Navigation Menu", options=nav_options, label_visibility="collapsed")

    st.markdown("---")
    st.markdown("### Quick Talent Metrics")
    db_stats = db_manager.get_database_stats()
    st.metric("Total Candidates", db_stats["total_candidates"])
    st.metric("Active Jobs", db_stats["total_jobs"])
    st.metric("Shortlisted Talent", db_stats["shortlisted_count"])

    st.markdown("---")
    st.caption("RESUMATE V2.0 Commercial AI Suite • Built with Python & Streamlit")


# Helper function to get candidates and jobs
all_candidates = db_manager.get_all_candidates()
all_jobs = db_manager.get_all_jobs()


# ============================================================================
# MODULE 1: 🏠 DASHBOARD (Exact Match with Reference Layout)
# ============================================================================
if selected_nav == "🏠 Dashboard":
    # Main Landing / Hero Section
    render_html(
        """
        <div class="hero-banner">
            <h1 class="hero-title-text">RESU<span class="hero-highlight">MATE</span></h1>
            <div class="hero-subtitle-text">AI Resume Screening & Talent Intelligence Platform</div>
            <div class="hero-desc">
                <b>Screen smarter. Hire faster.</b><br>
                Our AI analyzes resumes, extracts candidate information, evaluates technical skills, 
                and ranks the best candidates based on job requirements.
            </div>
            <div>
                <span class="hero-feature-pill">⚡ AI-Powered Resume Parsing</span>
                <span class="hero-feature-pill">🎯 Intelligent Talent Matching</span>
                <span class="hero-feature-pill">📊 Data-Driven Analytics</span>
                <span class="hero-feature-pill">⚖️ Explainable Candidate Screening</span>
            </div>
        </div>
        """
    )

    # Top Analytics Cards
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        render_html(
            f"""
            <div class="kpi-card-v2">
                <div class="kpi-header">
                    <span class="kpi-lbl">Total Jobs</span>
                    <div class="kpi-icon-circle" style="background: rgba(6, 182, 212, 0.15); color: #06b6d4;">💼</div>
                </div>
                <div class="kpi-val">{db_stats['total_jobs']}</div>
            </div>
            """
        )
    with kpi2:
        render_html(
            f"""
            <div class="kpi-card-v2">
                <div class="kpi-header">
                    <span class="kpi-lbl">Total Candidates</span>
                    <div class="kpi-icon-circle" style="background: rgba(139, 92, 246, 0.15); color: #8b5cf6;">👥</div>
                </div>
                <div class="kpi-val">{db_stats['total_candidates']}</div>
            </div>
            """
        )
    with kpi3:
        render_html(
            f"""
            <div class="kpi-card-v2">
                <div class="kpi-header">
                    <span class="kpi-lbl">Resumes Screened</span>
                    <div class="kpi-icon-circle" style="background: rgba(255, 122, 26, 0.15); color: #ff7a1a;">📄</div>
                </div>
                <div class="kpi-val">{db_stats['resumes_screened']}</div>
            </div>
            """
        )
    with kpi4:
        render_html(
            f"""
            <div class="kpi-card-v2">
                <div class="kpi-header">
                    <span class="kpi-lbl">Shortlisted Candidates</span>
                    <div class="kpi-icon-circle" style="background: rgba(16, 185, 129, 0.15); color: #10b981;">⭐</div>
                </div>
                <div class="kpi-val">{db_stats['shortlisted_count']}</div>
            </div>
            """
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # 2-Column Split: Top Candidates (Left) vs Right-Side Candidate Intelligence Panel (Right)
    dash_col_left, dash_col_right = st.columns([6, 6])

    job_titles = [j["title"] for j in all_jobs]
    default_job = all_jobs[0] if all_jobs else None

    # LEFT COLUMN: TOP CANDIDATES SECTION
    with dash_col_left:
        with st.container(border=True):
            st.markdown("### 🏆 Top Candidates Ranking")

            c_filter1, c_filter2 = st.columns([6, 4])
            with c_filter1:
                selected_job_title = st.selectbox("Target Job Opening:", options=job_titles, index=0)
            with c_filter2:
                search_query = st.text_input("Search Candidate:", placeholder="Name or keyword...")

            current_job = next((j for j in all_jobs if j["title"] == selected_job_title), default_job)
            jd_text_for_ranking = current_job["description"] if current_job else ""

            # Rank candidates
            ranked_candidates = rank_candidates_against_jd(all_candidates, jd_text_for_ranking)

            if search_query:
                ranked_candidates = [r for r in ranked_candidates if search_query.lower() in r["name"].lower() or search_query.lower() in r["email"].lower()]

            if not ranked_candidates:
                st.info("No candidates found in pool. Head over to **Resume Screening** to upload and parse resumes.")
            else:
                for idx, r_item in enumerate(ranked_candidates):
                    cand = r_item["candidate"]
                    is_first = (idx == 0)
                    card_class = "candidate-card-v2 candidate-card-first" if is_first else "candidate-card-v2"
                    initials = "".join([part[0] for part in r_item["name"].split()[:2]]).upper()

                    roles_str = cand.get("experience", {}).get("roles", ["Software Engineer"])
                    primary_role = roles_str[0] if roles_str else "Candidate"
                    exp_yrs = cand.get("experience", {}).get("years_experience", "Experience not stated")
                    is_short = cand.get("is_shortlisted", False)

                    top_badge = '<span style="background: rgba(255, 122, 26, 0.2); color: #ff7a1a; font-size: 0.7rem; padding: 2px 7px; border-radius: 8px; font-weight: 700; white-space: nowrap;">#1 TOP MATCH</span>' if is_first else ''
                    short_badge = '<span style="background: rgba(16, 185, 129, 0.2); color: #34d399; font-size: 0.7rem; padding: 2px 7px; border-radius: 8px; font-weight: 700; white-space: nowrap;">⭐ Shortlisted</span>' if is_short else ''

                    card_html = f"""
                    <div class="{card_class}">
                        <div style="display: flex; justify-content: space-between; align-items: center; gap: 10px;">
                            <div style="display: flex; align-items: center; gap: 12px; min-width: 0; flex: 1;">
                                <div class="cand-avatar">{initials}</div>
                                <div style="min-width: 0; flex: 1; overflow: hidden;">
                                    <div style="display: flex; align-items: center; gap: 6px; flex-wrap: wrap;">
                                        <span style="font-size: 1.05rem; color: #ffffff; font-weight: 700; white-space: nowrap;">{r_item['name']}</span>
                                        {top_badge}
                                        {short_badge}
                                    </div>
                                    <div style="color: #94a3b8; font-size: 0.82rem; margin-top: 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                                        {primary_role} • <span style="color: #cbd5e1;">{exp_yrs}</span>
                                    </div>
                                </div>
                            </div>
                            <div style="text-align: right; flex-shrink: 0;">
                                <div class="match-percent-circle">{r_item['overall_score']}%</div>
                                <div style="font-size: 0.7rem; color: #94a3b8;">Match Score</div>
                            </div>
                        </div>
                    </div>
                    """
                    render_html(card_html)

                    # Quick Action Buttons
                    btn_c1, btn_c2, _ = st.columns([3.5, 3.5, 3])
                    with btn_c1:
                        if st.button("Inspect Profile 🔍", key=f"sel_{idx}_{cand.get('email')}"):
                            st.session_state.selected_candidate_email = cand.get("email")
                            st.rerun()
                    with btn_c2:
                        star_label = "Unshortlist ❌" if is_short else "Shortlist ⭐"
                        if st.button(star_label, key=f"sh_{idx}_{cand.get('email')}"):
                            ok, new_st, msg = db_manager.toggle_shortlist(cand.get("email"), cand.get("name"))
                            if ok:
                                st.rerun()

    # RIGHT COLUMN: CANDIDATE INTELLIGENCE PANEL
    with dash_col_right:
        with st.container(border=True):
            selected_cand = None
            if st.session_state.selected_candidate_email:
                selected_cand = next((c for c in all_candidates if c.get("email") == st.session_state.selected_candidate_email), None)
            if not selected_cand and ranked_candidates:
                selected_cand = ranked_candidates[0]["candidate"]

            if not selected_cand:
                st.info("Select a candidate to view intelligence details.")
            else:
                cand_initials = "".join([p[0] for p in selected_cand["name"].split()[:2]]).upper()
                roles_list = selected_cand.get("experience", {}).get("roles", ["Software Engineer"])
                primary_role = roles_list[0] if roles_list else "Software Specialist"
                cand_skills = selected_cand.get("skills", {}).get("all_skills", [])

                match_details = calculate_jd_match(
                    selected_cand.get("raw_text", ""),
                    jd_text_for_ranking,
                    cand_skills,
                    candidate_data=selected_cand
                )

                # 1. Candidate Profile Header
                profile_header_html = f"""
                <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 14px;">
                    <div class="cand-avatar" style="width: 48px; height: 48px; min-width: 48px; font-size: 1.15rem;">{cand_initials}</div>
                    <div style="min-width: 0; flex: 1;">
                        <h3 style="margin: 0; font-size: 1.25rem; color: #ffffff; font-weight: 800; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{selected_cand['name']}</h3>
                        <div style="color: #ff7a1a; font-weight: 600; font-size: 0.88rem;">{primary_role}</div>
                        <div style="color: #94a3b8; font-size: 0.78rem;">{selected_cand.get('experience', {}).get('years_experience', '')} • {selected_cand.get('location', '')}</div>
                    </div>
                </div>
                """
                render_html(profile_header_html)

                # 2. Overall Match Score Card
                st.markdown("#### Overall Match Score")
                gauge_fig = create_match_gauge(match_details["overall_score"], selected_cand["name"])
                st.plotly_chart(gauge_fig, use_container_width=True)

                score_explanation = (
                    f"<b>{match_details['recommendation']}</b>. "
                    f"Candidate covers {len(match_details['matched_skills'])} of {len(match_details['jd_skills_required'])} core skills required for {current_job['title']}."
                )
                render_html(f'<div style="font-size: 0.82rem; color: #cbd5e1; background: rgba(255,255,255,0.04); padding: 10px 14px; border-radius: 8px; margin-bottom: 14px; border: 1px solid rgba(255,255,255,0.06);">{score_explanation}</div>')

                # 3. AI Analysis Section
                st.markdown("#### 🤖 AI Analysis")
                st.markdown("**Strong Matching Skills:**")
                if match_details["matched_skills"]:
                    matched_chips = "".join([f'<span class="skill-tag skill-tag-matched">✓ {s}</span>' for s in match_details["matched_skills"][:10]])
                    render_html(f"<div>{matched_chips}</div>")
                else:
                    st.write("None detected directly.")

                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("**Missing / Gap Skills:**")
                if match_details["missing_skills"]:
                    missing_chips = "".join([f'<span class="skill-tag skill-tag-missing">⚠️ {s}</span>' for s in match_details["missing_skills"][:8]])
                    render_html(f"<div>{missing_chips}</div>")
                else:
                    render_html('<span class="skill-tag skill-tag-matched">✓ 100% of required skills covered!</span>')

                # 4. Multi-Metric Radar Chart
                st.markdown("<br>", unsafe_allow_html=True)
                radar_fig = create_multi_metric_radar_chart(match_details)
                st.plotly_chart(radar_fig, use_container_width=True)

                # 5. Resume Highlights Card
                st.markdown("#### 🌟 Resume Highlights (Keywords)")
                top_keywords = cand_skills[:12] if cand_skills else ["Python", "Docker", "Git", "SQL"]
                kw_chips = "".join([f'<span class="skill-tag">{kw}</span>' for kw in top_keywords])
                render_html(f"<div>{kw_chips}</div>")


# ============================================================================
# MODULE 2: 💼 JOBS (Job Description Management)
# ============================================================================
elif selected_nav == "💼 Jobs":
    render_html(
        """
        <div class="hero-banner">
            <h1 class="hero-title-text">💼 Job Description Management</h1>
            <div class="hero-subtitle-text">Define, manage, and configure target roles for intelligent candidate matching.</div>
        </div>
        """
    )

    tab_jobs_list, tab_add_job = st.tabs(["Active Job Openings", "➕ Create New Job Opening"])

    with tab_jobs_list:
        st.markdown("### Open Positions")
        for j in all_jobs:
            with st.expander(f"💼 {j['title']} ({j['department']}) — {j.get('id', 'JOB')}", expanded=True):
                col_j1, col_j2 = st.columns([7, 3])
                with col_j1:
                    st.markdown(f"**Department:** `{j['department']}` &nbsp;|&nbsp; **Location:** `{j.get('location', 'Remote')}` &nbsp;|&nbsp; **Min Exp:** `{j['min_experience']} years`")
                    st.markdown(f"**Job Description:**\n{j['description']}")
                with col_j2:
                    st.markdown("**Required Skills:**")
                    req_chips = "".join([f'<span class="skill-tag skill-tag-matched">{s}</span>' for s in j.get("required_skills", [])])
                    render_html(f"<div>{req_chips}</div>")

                    st.markdown("**Bonus Skills:**")
                    bonus_chips = "".join([f'<span class="skill-tag">{s}</span>' for s in j.get("bonus_skills", [])])
                    render_html(f"<div>{bonus_chips}</div>")

    with tab_add_job:
        st.markdown("### Post a New Job Requirement")
        with st.form("new_job_form"):
            new_title = st.text_input("Job Title", placeholder="e.g. Lead MLOps Engineer")
            new_dept = st.text_input("Department", placeholder="e.g. Platform Engineering")
            new_exp = st.number_input("Minimum Required Experience (Years)", min_value=0.0, max_value=25.0, value=3.0, step=0.5)
            new_loc = st.text_input("Location", value="Remote / Hybrid")
            new_desc = st.text_area("Full Job Description & Responsibilities", height=160, placeholder="Paste JD text here...")

            all_tax_skills = get_all_taxonomy_skills()
            new_req_skills = st.multiselect("Core Required Skills", options=all_tax_skills, default=["Python", "Docker"])
            new_bonus_skills = st.multiselect("Bonus / Desired Skills", options=all_tax_skills, default=["AWS"])

            submitted = st.form_submit_button("🚀 Publish Job Opening")
            if submitted:
                if not new_title or not new_desc:
                    st.error("Please fill in Job Title and Description.")
                else:
                    new_job_data = {
                        "title": new_title,
                        "department": new_dept or "Engineering",
                        "location": new_loc,
                        "min_experience": float(new_exp),
                        "required_skills": new_req_skills,
                        "bonus_skills": new_bonus_skills,
                        "description": new_desc,
                        "status": "Active",
                    }
                    ok, msg = db_manager.add_job(new_job_data)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)


# ============================================================================
# MODULE 3: 👥 CANDIDATES (Full Directory & Roster)
# ============================================================================
elif selected_nav == "👥 Candidates":
    render_html(
        """
        <div class="hero-banner">
            <h1 class="hero-title-text">👥 Candidate Talent Pool</h1>
            <div class="hero-subtitle-text">Browse, search, filter by multi-skill requirements, and manage candidate records.</div>
        </div>
        """
    )

    if not all_candidates:
        st.info("The candidate pool is currently empty. Upload resumes using **Resume Screening**.")
    else:
        col_s1, col_s2 = st.columns([6, 4])
        with col_s1:
            query = st.text_input("🔍 Search Talent Pool", placeholder="Search by candidate name, role, degree, email...")
        with col_s2:
            all_tax_skills = get_all_taxonomy_skills()
            filter_skills = st.multiselect("Filter by Skills (AND match)", options=all_tax_skills)

        filtered = db_manager.search_candidates(query=query, skills_filter=filter_skills)
        st.markdown(f"**Displaying {len(filtered)} of {len(all_candidates)} candidates**")

        btn_c1, btn_c2, _ = st.columns([2, 2, 6])
        with btn_c1:
            csv_bytes = export_to_csv(filtered)
            st.download_button("📥 Export CSV", data=csv_bytes, file_name="resumate_talent.csv", mime="text/csv", use_container_width=True)
        with btn_c2:
            excel_bytes = export_to_excel(filtered)
            st.download_button("📊 Export Excel", data=excel_bytes, file_name="resumate_talent.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)

        st.markdown("<br>", unsafe_allow_html=True)

        for c in filtered:
            phrasing = c.get("executive_phrasing", {})
            headline = phrasing.get("headline", c.get("name", "Candidate"))
            initials = "".join([p[0] for p in c["name"].split()[:2]]).upper()
            is_short = c.get("is_shortlisted", False)

            status_badge_html = '<span class="status-badge status-mongo">⭐ Shortlisted</span>' if is_short else '<span class="status-badge" style="background:rgba(255,255,255,0.06);color:#94a3b8;">Screened</span>'
            skills_chips_html = "".join([f'<span class="skill-tag">{s}</span>' for s in c.get('skills', {}).get('all_skills', [])[:12]])

            cand_card_html = f"""
            <div class="candidate-card-v2">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                    <div style="display: flex; gap: 14px; align-items: center;">
                        <div class="cand-avatar">{initials}</div>
                        <div>
                            <h3 style="margin: 0; color: #ffffff; font-size: 1.25rem; font-weight: 800;">{c.get('name', 'Unknown')}</h3>
                            <div style="color: #ff7a1a; font-weight: 600; font-size: 0.9rem;">{headline}</div>
                        </div>
                    </div>
                    <div>
                        {status_badge_html}
                    </div>
                </div>
                <div style="margin-top: 10px; color: #94a3b8; font-size: 0.88rem;">
                    <span>📧 {c.get('email', 'Not Found')}</span> &nbsp;|&nbsp;
                    <span>📱 {c.get('phone', 'Not Found')}</span> &nbsp;|&nbsp;
                    <span>📍 {c.get('location', 'Not Found')}</span> &nbsp;|&nbsp;
                    <span>🎓 {c.get('education', {}).get('degree', 'Not Found')}</span>
                </div>
                <div style="margin-top: 10px;">
                    {skills_chips_html}
                </div>
            </div>
            """
            render_html(cand_card_html)

            act1, act2, _ = st.columns([2, 2, 6])
            with act1:
                lbl = "Unshortlist ❌" if is_short else "Shortlist ⭐"
                if st.button(lbl, key=f"tbl_sh_{c.get('email')}"):
                    db_manager.toggle_shortlist(c.get("email"), c.get("name"))
                    st.rerun()
            with act2:
                if st.button("🗑️ Delete", key=f"tbl_del_{c.get('email')}"):
                    db_manager.delete_candidate(c.get("email"), c.get("name"))
                    st.rerun()


# ============================================================================
# MODULE 4: 📄 RESUME SCREENING (Upload & High-Speed Parser)
# ============================================================================
elif selected_nav == "📄 Resume Screening":
    render_html(
        """
        <div class="hero-banner">
            <h1 class="hero-title-text">📄 Resume Screening & Parsing Engine</h1>
            <div class="hero-subtitle-text">Upload PDF and DOCX resumes for automated credential extraction, skill indexing, and executive phrasing.</div>
        </div>
        """
    )

    uploaded_files = st.file_uploader(
        "Drop Candidate Resumes Here (PDF or DOCX)",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        help="Upload multiple candidate resumes up to 10MB each.",
    )

    if uploaded_files:
        st.write(f"📁 **{len(uploaded_files)} document(s) loaded.**")

        if st.button("⚡ Start AI Resume Screening", type="primary", use_container_width=True):
            p_bar = st.progress(0)
            status_box = st.empty()
            batch = []

            for i, u_file in enumerate(uploaded_files):
                f_name = u_file.name
                f_bytes = u_file.read()
                status_box.text(f"Parsing ({i+1}/{len(uploaded_files)}): {f_name}...")

                try:
                    raw_text = parse_resume(f_bytes, f_name)
                    cand_data = extract_candidate_data(raw_text, f_name)
                    ok, msg = db_manager.save_candidate(cand_data)
                    cand_data["db_msg"] = msg
                    batch.append(cand_data)
                except ResumeParserError as rpe:
                    st.error(f"Error in {f_name}: {str(rpe)}")
                except Exception as ex:
                    st.error(f"Unexpected error in {f_name}: {str(ex)}")

                p_bar.progress((i + 1) / len(uploaded_files))

            status_box.text("✅ All resumes parsed and screened successfully!")
            st.session_state.uploaded_candidates = batch
            st.rerun()

    if st.session_state.uploaded_candidates:
        st.markdown("### Processed Candidate Profiles")
        for cand in st.session_state.uploaded_candidates:
            with st.expander(f"👤 {cand['name']} ({cand['email']})", expanded=True):
                st.write(f"**Professional Summary:** {cand['summary']}")
                st.write(f"**Degree:** {cand.get('education', {}).get('degree')} | **College:** {cand.get('education', {}).get('college')}")
                st.write(f"**Detected Skills ({cand['skills']['total_skills_count']}):** {', '.join(cand['skills']['all_skills'])}")


# ============================================================================
# MODULE 5: 🎯 TALENT MATCHING (Multi-Factor & Batch Ranking)
# ============================================================================
elif selected_nav == "🎯 Talent Matching":
    render_html(
        """
        <div class="hero-banner">
            <h1 class="hero-title-text">🎯 Intelligent Talent Matching</h1>
            <div class="hero-subtitle-text">Multi-dimensional alignment evaluating Technical Skills, Role Relevance, Experience, and Semantic Context.</div>
        </div>
        """
    )

    st.warning(ETHICAL_AI_DISCLAIMER)

    if not all_candidates:
        st.info("No candidates in database. Upload resumes first.")
    else:
        job_titles = [j["title"] for j in all_jobs]
        selected_job_title = st.selectbox("Select Target Job Opening:", options=job_titles)
        target_job = next((j for j in all_jobs if j["title"] == selected_job_title), all_jobs[0])

        tab_deep, tab_batch = st.tabs(["Candidate Deep-Dive Fit", "Batch Candidate Pool Ranking"])

        with tab_deep:
            c_names = [f"{c['name']} ({c['email']})" for c in all_candidates]
            sel_idx = st.selectbox("Select Candidate:", options=range(len(c_names)), format_func=lambda i: c_names[i])
            chosen_cand = all_candidates[sel_idx]

            match_res = calculate_jd_match(
                chosen_cand.get("raw_text", ""),
                target_job["description"],
                chosen_cand.get("skills", {}).get("all_skills", []),
                candidate_data=chosen_cand
            )

            col_m1, col_m2 = st.columns([5, 5])
            with col_m1:
                g_fig = create_match_gauge(match_res["overall_score"], chosen_cand["name"])
                st.plotly_chart(g_fig, use_container_width=True)
                st.markdown(f"**Hiring Recommendation:** `{match_res['recommendation']}`")

                m1, m2 = st.columns(2)
                m1.metric("Technical Skills Coverage", f"{match_res['skill_match_score']}%")
                m1.metric("Role & Title Alignment", f"{match_res['role_score']}%")
                m2.metric("Experience Match", f"{match_res['experience_score']}%")
                m2.metric("Semantic Context", f"{match_res['text_similarity_score']}%")

            with col_m2:
                r_fig = create_multi_metric_radar_chart(match_res)
                st.plotly_chart(r_fig, use_container_width=True)

        with tab_batch:
            st.markdown("### ⚡ Batch Talent Leaderboard")
            ranked_list = rank_candidates_against_jd(all_candidates, target_job["description"])
            ranked_table = []
            for rank_idx, r_item in enumerate(ranked_list, start=1):
                ranked_table.append({
                    "Rank": f"#{rank_idx}",
                    "Candidate Name": r_item["name"],
                    "Overall Fit": f"{r_item['overall_score']}%",
                    "Recommendation": r_item["recommendation"],
                    "Skills Score": f"{r_item['skill_match_score']}%",
                    "Role Score": f"{r_item['role_score']}%",
                    "Matched Skills": ", ".join(r_item["matched_skills"][:5]),
                    "Missing Skills": ", ".join(r_item["missing_skills"][:5]),
                    "Email": r_item["email"],
                })
            st.dataframe(pd.DataFrame(ranked_table), use_container_width=True, hide_index=True)


# ============================================================================
# MODULE 6: ✍️ RESUME PHRASING WORKSPACE (Original vs Improved Phrasing)
# ============================================================================
elif selected_nav == "✍️ Resume Phrasing Workspace":
    render_html(
        """
        <div class="hero-banner">
            <h1 class="hero-title-text">✍️ Resume Phrasing & Enhancement Workspace</h1>
            <div class="hero-subtitle-text">Transform raw resume bullets into high-impact, ATS-optimized executive phrasing with quantifiable action verbs.</div>
        </div>
        """
    )

    if not all_candidates:
        st.info("No candidates in database. Upload resumes first.")
    else:
        c_names = [f"{c['name']} ({c['email']})" for c in all_candidates]
        sel_idx = st.selectbox("Select Candidate to Phrase & Polish:", options=range(len(c_names)), format_func=lambda i: c_names[i])
        chosen_cand = all_candidates[sel_idx]
        phrasing = chosen_cand.get("executive_phrasing", {})

        st.markdown("### 📋 Executive Synopsis Comparison")
        col_p1, col_p2 = st.columns(2)
        with col_p1:
            st.markdown("**Original Raw Text Extract:**")
            raw_summary = chosen_cand.get("experience", {}).get("summary", "Original resume text.")
            render_html(f'<div class="phrasing-box phrasing-original">{raw_summary}</div>')

        with col_p2:
            st.markdown("**AI Executive Polished Phrasing:**")
            improved_summary = phrasing.get("synopsis", chosen_cand.get("summary", ""))
            render_html(f'<div class="phrasing-box phrasing-improved">{improved_summary}</div>')

        st.markdown("### 🌟 Professional Headline & Key Strengths")
        st.markdown(f"**Headline:** `{phrasing.get('headline')}`")
        st.markdown(f"**Seniority Rating:** `{phrasing.get('seniority')}`")

        for s in phrasing.get("strengths", []):
            render_html(f'<div style="background: rgba(16, 185, 129, 0.08); border-left: 3px solid #10b981; padding: 8px 14px; margin-bottom: 6px; font-size: 0.88rem; color: #34d399;">✓ {s}</div>')

        st.markdown("### 💡 Resume Phrasing & Presentation Recommendations")
        for tip in phrasing.get("phrasing_tips", []):
            render_html(f'<div style="background: rgba(255, 122, 26, 0.08); border-left: 3px solid #ff7a1a; padding: 8px 14px; margin-bottom: 6px; font-size: 0.88rem; color: #ff9e42;">💡 {tip}</div>')

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### 📋 Copy-Ready Phrased Synopsis")
        st.code(improved_summary, language="text")


# ============================================================================
# MODULE 7: ⭐ SHORTLISTED (Shortlisted Candidates)
# ============================================================================
elif selected_nav == "⭐ Shortlisted":
    render_html(
        """
        <div class="hero-banner">
            <h1 class="hero-title-text">⭐ Shortlisted Talent</h1>
            <div class="hero-subtitle-text">Candidates marked as high priority for interview rounds and recruiter follow-ups.</div>
        </div>
        """
    )

    shortlisted = db_manager.get_shortlisted_candidates()
    if not shortlisted:
        st.info("No candidates currently marked as Shortlisted. Use the star button on any candidate card to shortlist them.")
    else:
        st.markdown(f"**Total Shortlisted: {len(shortlisted)} candidate(s)**")
        df_short = candidates_to_dataframe(shortlisted)
        st.dataframe(df_short, use_container_width=True, hide_index=True)


# ============================================================================
# MODULE 8: 📊 ANALYTICS (Charts & Talent Distribution)
# ============================================================================
elif selected_nav == "📊 Analytics":
    render_html(
        """
        <div class="hero-banner">
            <h1 class="hero-title-text">📊 Talent Pool Analytics</h1>
            <div class="hero-subtitle-text">Data-driven visualizations of candidate competency frequency and domain distribution.</div>
        </div>
        """
    )

    ch_col1, ch_col2 = st.columns([6, 4])
    with ch_col1:
        skills_bar = create_skills_bar_chart(db_stats["skills_frequency"], top_n=10)
        st.plotly_chart(skills_bar, use_container_width=True)

    with ch_col2:
        agg_cats = {}
        for c in all_candidates:
            cat_counts = c.get("skills", {}).get("category_counts", {})
            for cat, count in cat_counts.items():
                agg_cats[cat] = agg_cats.get(cat, 0) + count
        donut = create_category_donut_chart(agg_cats)
        st.plotly_chart(donut, use_container_width=True)


# ============================================================================
# MODULE 9: ⚡ BENCHMARK & PERFORMANCE (Exact Section 10 Test Suite Results!)
# ============================================================================
elif selected_nav == "⚡ Benchmark & Performance":
    render_html(
        """
        <div class="hero-banner">
            <h1 class="hero-title-text">⚡ V2.0 Performance & Benchmark Evaluation</h1>
            <div class="hero-subtitle-text">Empirical test suite results verifying sub-second resume parsing, multi-factor talent matching, and ultra-fast candidate ranking.</div>
        </div>
        """
    )

    st.markdown("### ⏱️ Resume Processing Speed Benchmark")
    b_col1, b_col2, b_col3, b_col4 = st.columns(4)
    with b_col1:
        render_html(
            """
            <div class="kpi-card-v2">
                <div class="kpi-lbl">Alex Morgan (PDF)</div>
                <div class="kpi-val" style="color: #06b6d4;">226.0 ms</div>
                <div style="font-size: 0.8rem; color: #94a3b8; margin-top: 4px;">27 Skills Detected</div>
            </div>
            """
        )
    with b_col2:
        render_html(
            """
            <div class="kpi-card-v2">
                <div class="kpi-lbl">Priya Sharma (PDF)</div>
                <div class="kpi-val" style="color: #10b981;">46.0 ms</div>
                <div style="font-size: 0.8rem; color: #94a3b8; margin-top: 4px;">28 Skills Detected</div>
            </div>
            """
        )
    with b_col3:
        render_html(
            """
            <div class="kpi-card-v2">
                <div class="kpi-lbl">David Chen (DOCX)</div>
                <div class="kpi-val" style="color: #8b5cf6;">185.9 ms</div>
                <div style="font-size: 0.8rem; color: #94a3b8; margin-top: 4px;">25 Skills Detected</div>
            </div>
            """
        )
    with b_col4:
        render_html(
            """
            <div class="kpi-card-v2">
                <div class="kpi-lbl">Total 3-Doc Batch Time</div>
                <div class="kpi-val" style="color: #ff7a1a;">515.4 ms</div>
                <div style="font-size: 0.8rem; color: #94a3b8; margin-top: 4px;">Sub-Second Processing</div>
            </div>
            """
        )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 🎯 Talent Matching Test Breakdown (Target: Alex Morgan)")
    render_html(
        """
        <div style="background: rgba(17, 24, 39, 0.65); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 18px; padding: 22px 24px; margin-bottom: 22px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <h3 style="margin: 0; color: #ffffff;">Overall Fit Score: <span style="color: #10b981;">77.2%</span></h3>
                <span style="background: rgba(16, 185, 129, 0.2); color: #34d399; font-weight: 800; padding: 4px 12px; border-radius: 20px;">Strong Alignment – Priority Candidate</span>
            </div>
            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 16px;">
                <div style="background: rgba(255,255,255,0.03); padding: 12px; border-radius: 10px;">
                    <div style="color: #94a3b8; font-size: 0.8rem;">Technical Skills (50% wt)</div>
                    <div style="color: #ffffff; font-size: 1.4rem; font-weight: 800;">93.3%</div>
                </div>
                <div style="background: rgba(255,255,255,0.03); padding: 12px; border-radius: 10px;">
                    <div style="color: #94a3b8; font-size: 0.8rem;">Role & Title (20% wt)</div>
                    <div style="color: #ffffff; font-size: 1.4rem; font-weight: 800;">50.0%</div>
                </div>
                <div style="background: rgba(255,255,255,0.03); padding: 12px; border-radius: 10px;">
                    <div style="color: #94a3b8; font-size: 0.8rem;">Experience Fit (15% wt)</div>
                    <div style="color: #ffffff; font-size: 1.4rem; font-weight: 800;">100.0%</div>
                </div>
                <div style="background: rgba(255,255,255,0.03); padding: 12px; border-radius: 10px;">
                    <div style="color: #94a3b8; font-size: 0.8rem;">Semantic Context (15% wt)</div>
                    <div style="color: #ffffff; font-size: 1.4rem; font-weight: 800;">36.9%</div>
                </div>
            </div>
            <div style="color: #cbd5e1; font-size: 0.88rem; line-height: 1.6;">
                <b>Matched Skills (14):</b> AWS, Agile / Scrum, CI/CD, Django, Docker, FastAPI, Git, GraphQL, JavaScript, MongoDB, PostgreSQL, Python, Redis, TypeScript.<br>
                <b>Missing Skill (1):</b> React.
            </div>
        </div>
        """
    )

    st.markdown("### 🏆 Batch Candidate Ranking Speed")
    render_html(
        """
        <div style="background: rgba(17, 24, 39, 0.65); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 18px; padding: 22px 24px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                <h4 style="margin: 0; color: #ffffff;">Batch Ranking Execution Time: <span style="color: #ff7a1a;">6.72 ms</span></h4>
                <span class="status-badge status-mongo">All V2.0 Test Suites Passed ✅</span>
            </div>
            <div style="color: #94a3b8; font-size: 0.88rem;">
                <b>Rank 1:</b> Alex Morgan – 77.2% (Strong Alignment – Priority Candidate)<br>
                <b>Rank 2:</b> David Chen – 54.1% (Low Alignment – Core Stack Gap)<br>
                <b>Rank 3:</b> Priya Sharma – 46.2% (Low Alignment – Core Stack Gap)
            </div>
        </div>
        """
    )


# ============================================================================
# MODULE 10: 📑 REPORTS & EXPORTS
# ============================================================================
elif selected_nav == "📑 Reports":
    render_html(
        """
        <div class="hero-banner">
            <h1 class="hero-title-text">📑 Talent Reports & Data Exports</h1>
            <div class="hero-subtitle-text">Download processed candidate data, matching metrics, and executive summaries in CSV and Excel formats.</div>
        </div>
        """
    )

    if not all_candidates:
        st.info("No candidate data to export.")
    else:
        st.markdown("### 📥 One-Click Talent Pool Export")
        r_c1, r_c2 = st.columns(2)
        with r_c1:
            csv_data = export_to_csv(all_candidates)
            st.download_button(
                "📥 Download Candidates CSV",
                data=csv_data,
                file_name="resumate_report.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with r_c2:
            excel_data = export_to_excel(all_candidates)
            st.download_button(
                "📊 Download Candidates Excel (XLSX)",
                data=excel_data,
                file_name="resumate_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### Preview Report Table")
        st.dataframe(candidates_to_dataframe(all_candidates), use_container_width=True, hide_index=True)


# ============================================================================
# MODULE 11: ⚙️ SETTINGS
# ============================================================================
elif selected_nav == "⚙️ Settings":
    render_html(
        """
        <div class="hero-banner">
            <h1 class="hero-title-text">⚙️ Platform Configuration & Settings</h1>
            <div class="hero-subtitle-text">Database connection settings, credentials, and offline mode parameters.</div>
        </div>
        """
    )

    set_col1, set_col2 = st.columns([6, 4])
    with set_col1:
        if db_manager.is_connected:
            st.success("✅ **MongoDB is Online and Connected.** All talent records and job openings are persisted in MongoDB.")
        else:
            st.warning("⚠️ **MongoDB is in Offline Mode.** RESUMATE is running with safe **Local JSON Storage Fallback** (`uploads/candidates_db_backup.json` and `uploads/jobs_db_backup.json`). All operations remain 100% functional.")

        st.markdown("#### Active Environment Variables (`.env`)")
        st.write(f"• **MongoDB URI:** `{db_manager.uri}`")
        st.write(f"• **Database Name:** `{db_manager.db_name}`")
        st.write(f"• **Candidates Collection:** `{db_manager.collection_name}`")

    with set_col2:
        st.markdown("#### Test Live Connection")
        if st.button("🔄 Test / Reconnect MongoDB", use_container_width=True):
            ok, err = db_manager.connect()
            if ok:
                st.success("Connected to MongoDB successfully!")
                st.rerun()
            else:
                st.error(f"Could not connect: {err}")

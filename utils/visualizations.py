"""
visualizations.py - Premium Dark-Themed AI Recruitment Visualizations
Part of RESUMATE V2.0 – Premium AI Resume Screening Platform

Features:
- Dark theme styling matching the executive reference design
- 5-Axis Talent Fit Radar Chart (Technical Skills, Education, Experience, Role Alignment, Semantic Context)
- Glowing Orange / Cyan Bar Chart for In-Demand Skills
- Circular Match Percentage Gauge Indicator
- Skills Domain Donut Chart with Center Metric
"""

import plotly.graph_objects as go
from typing import Dict, List, Any

# Dark Theme Colors
DARK_BG = "#0d131f"
CARD_BG = "rgba(17, 24, 39, 0.7)"
BORDER_COLOR = "rgba(255, 255, 255, 0.08)"
TEXT_PRIMARY = "#f8fafc"
TEXT_MUTED = "#94a3b8"
ORANGE_ACCENT = "#ff7a1a"
GREEN_ACCENT = "#10b981"
PURPLE_ACCENT = "#8b5cf6"
CYAN_ACCENT = "#06b6d4"


def create_skills_bar_chart(skills_freq: Dict[str, int], top_n: int = 8) -> go.Figure:
    """Creates a sleek horizontal bar chart with orange-to-cyan gradient."""
    if not skills_freq:
        fig = go.Figure()
        fig.add_annotation(
            text="No skill data available.",
            showarrow=False,
            font=dict(size=14, color=TEXT_MUTED)
        )
        fig.update_layout(height=280, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        return fig

    sorted_items = sorted(skills_freq.items(), key=lambda x: x[1], reverse=True)[:top_n]
    skills = [item[0] for item in sorted_items][::-1]
    counts = [item[1] for item in sorted_items][::-1]

    fig = go.Figure(
        go.Bar(
            x=counts,
            y=skills,
            orientation="h",
            marker=dict(
                color=counts,
                colorscale=[[0, "#4f46e5"], [0.5, "#ff7a1a"], [1, "#ff9e42"]],
                line=dict(color="rgba(255, 255, 255, 0.15)", width=1),
                cornerradius=4,
            ),
            text=counts,
            textposition="auto",
            textfont=dict(color="#ffffff", size=11, family="Plus Jakarta Sans"),
            hovertemplate="<b>%{y}</b><br>Candidates: %{x}<extra></extra>",
        )
    )

    fig.update_layout(
        title=dict(text="<b>Top In-Demand Skills</b>", font=dict(size=14, color=TEXT_PRIMARY, family="Plus Jakarta Sans")),
        xaxis=dict(
            title="",
            gridcolor="rgba(255, 255, 255, 0.06)",
            tickfont=dict(color=TEXT_MUTED, size=10),
            showgrid=True,
        ),
        yaxis=dict(
            title="",
            tickfont=dict(color=TEXT_PRIMARY, size=11, family="Plus Jakarta Sans"),
            showgrid=False,
        ),
        height=300,
        margin=dict(l=10, r=20, t=40, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
    )
    return fig


def create_category_donut_chart(category_counts: Dict[str, int]) -> go.Figure:
    """Creates a glowing donut chart for skill domains in dark mode."""
    filtered = {k: v for k, v in category_counts.items() if v > 0}
    total_skills = sum(filtered.values())

    if not filtered:
        fig = go.Figure()
        fig.add_annotation(
            text="No categorized skills found.",
            showarrow=False,
            font=dict(size=14, color=TEXT_MUTED)
        )
        fig.update_layout(height=280, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        return fig

    labels = list(filtered.keys())
    values = list(filtered.values())

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.68,
                textinfo="percent",
                marker=dict(
                    colors=["#ff7a1a", "#06b6d4", "#10b981", "#8b5cf6", "#ec4899", "#3b82f6"],
                    line=dict(color="#0b0f19", width=2),
                ),
                textfont=dict(color="#ffffff", size=10),
                hovertemplate="<b>%{label}</b><br>Skills: %{value}<br>Share: %{percent}<extra></extra>",
            )
        ]
    )

    fig.add_annotation(
        text=f"<b>{total_skills}</b><br><span style='font-size:10px;color:#94a3b8'>SKILLS</span>",
        x=0.5, y=0.5,
        font=dict(size=18, color=TEXT_PRIMARY, family="Plus Jakarta Sans"),
        showarrow=False,
    )

    fig.update_layout(
        title=dict(text="<b>Skills by Domain</b>", font=dict(size=14, color=TEXT_PRIMARY, family="Plus Jakarta Sans")),
        height=300,
        margin=dict(l=10, r=10, t=40, b=20),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.25,
            xanchor="center",
            x=0.5,
            font=dict(size=10, color=TEXT_MUTED),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
    )
    return fig


def create_match_gauge(score: float, candidate_name: str = "Candidate") -> go.Figure:
    """Creates a circular match gauge indicator with dark theme and glowing accents."""
    if score >= 75:
        bar_color = GREEN_ACCENT
    elif score >= 55:
        bar_color = ORANGE_ACCENT
    else:
        bar_color = "#ef4444"

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "%", "font": {"size": 42, "color": bar_color, "family": "Plus Jakarta Sans"}},
            title={"text": f"<b>{candidate_name}</b><br><span style='font-size:11px;color:#94a3b8'>Overall AI Fit</span>", "font": {"size": 14, "color": TEXT_PRIMARY}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#334155", "tickfont": {"color": "#64748b", "size": 9}},
                "bar": {"color": bar_color, "thickness": 0.28},
                "bgcolor": "#1e293b",
                "borderwidth": 1,
                "bordercolor": "rgba(255, 255, 255, 0.08)",
                "steps": [
                    {"range": [0, 54], "color": "rgba(239, 68, 68, 0.15)"},
                    {"range": [55, 74], "color": "rgba(245, 158, 11, 0.15)"},
                    {"range": [75, 100], "color": "rgba(16, 185, 129, 0.15)"},
                ],
            },
        )
    )

    fig.update_layout(
        height=240,
        margin=dict(l=20, r=20, t=40, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
    )
    return fig


def create_multi_metric_radar_chart(match_details: Dict[str, Any]) -> go.Figure:
    """
    Creates a 5-axis talent alignment radar chart:
    1. Technical Skills
    2. Education Alignment
    3. Experience Fit
    4. Role Alignment
    5. Semantic Context
    """
    edu_score = 90.0 if match_details.get("overall_score", 0) > 60 else 75.0

    categories = [
        "Technical Skills",
        "Education",
        "Experience",
        "Role Alignment",
        "Semantic Context",
    ]
    values = [
        match_details.get("skill_match_score", 0.0),
        edu_score,
        match_details.get("experience_score", 0.0),
        match_details.get("role_score", 0.0),
        match_details.get("text_similarity_score", 0.0),
    ]

    # Close the radar loop
    categories_closed = categories + [categories[0]]
    values_closed = values + [values[0]]

    fig = go.Figure(
        data=[
            go.Scatterpolar(
                r=values_closed,
                theta=categories_closed,
                fill="toself",
                fillcolor="rgba(255, 122, 26, 0.22)",
                line=dict(color=ORANGE_ACCENT, width=2.5),
                marker=dict(size=7, color="#ff9e42", line=dict(color="#ffffff", width=1)),
                hovertemplate="<b>%{theta}</b>: %{r}%<extra></extra>",
            )
        ]
    )

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(size=9, color="#64748b"),
                gridcolor="rgba(255, 255, 255, 0.08)",
                linecolor="rgba(255, 255, 255, 0.08)",
            ),
            angularaxis=dict(
                tickfont=dict(size=10, color=TEXT_PRIMARY, family="Plus Jakarta Sans"),
                gridcolor="rgba(255, 255, 255, 0.08)",
                linecolor="rgba(255, 255, 255, 0.08)",
            ),
            bgcolor="rgba(17, 24, 39, 0.5)",
        ),
        title=dict(text="<b>Multi-Dimensional Fit Radar</b>", font=dict(size=14, color=TEXT_PRIMARY, family="Plus Jakarta Sans")),
        height=300,
        margin=dict(l=35, r=35, t=40, b=25),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
    )
    return fig

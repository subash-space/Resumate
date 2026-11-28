"""
generate_samples.py - Generates Realistic Fictional Test Resumes (PDF & DOCX)
Part of RESUMATE – AI-Powered Resume Parser

This utility creates three comprehensive, fictional candidate resumes:
1. Alex Morgan - Senior Python & Cloud Developer (PDF)
2. Priya Sharma - Data Scientist & ML Engineer (PDF)
3. David Chen - Full-Stack Engineer (DOCX)
"""

import os
import fitz  # pymupdf
from docx import Document

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "sample_resumes")
os.makedirs(SAMPLES_DIR, exist_ok=True)


def create_pdf_resume(file_path: str, candidate_data: dict):
    """Generates a structured, clean PDF resume using PyMuPDF."""
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)  # Standard A4 size

    y = 50
    # 1. Candidate Name
    page.insert_text(fitz.Point(50, y), candidate_data["name"], fontsize=20, fontname="helv", color=(0.1, 0.1, 0.3))
    y += 24

    # 2. Contact details
    contact_line = f"Email: {candidate_data['email']} | Phone: {candidate_data['phone']} | Location: {candidate_data['location']}"
    page.insert_text(fitz.Point(50, y), contact_line, fontsize=9.5, fontname="helv", color=(0.3, 0.3, 0.3))
    y += 16
    social_line = f"LinkedIn: {candidate_data['linkedin']} | GitHub: {candidate_data['github']}"
    page.insert_text(fitz.Point(50, y), social_line, fontsize=9.5, fontname="helv", color=(0.2, 0.4, 0.8))
    y += 26

    # 3. Professional Summary
    page.insert_text(fitz.Point(50, y), "PROFESSIONAL SUMMARY", fontsize=11, fontname="helv", color=(0.1, 0.2, 0.5))
    y += 14
    for line in candidate_data["summary_lines"]:
        page.insert_text(fitz.Point(50, y), line, fontsize=9, fontname="helv")
        y += 13
    y += 14

    # 4. Education
    page.insert_text(fitz.Point(50, y), "EDUCATION", fontsize=11, fontname="helv", color=(0.1, 0.2, 0.5))
    y += 14
    page.insert_text(fitz.Point(50, y), f"Degree: {candidate_data['degree']}", fontsize=9.5, fontname="helv")
    y += 13
    page.insert_text(fitz.Point(50, y), f"Institution: {candidate_data['college']}", fontsize=9, fontname="helv", color=(0.2, 0.2, 0.2))
    y += 20

    # 5. Technical Skills
    page.insert_text(fitz.Point(50, y), "TECHNICAL SKILLS", fontsize=11, fontname="helv", color=(0.1, 0.2, 0.5))
    y += 14
    for cat, skills in candidate_data["skills_dict"].items():
        skills_str = f"• {cat}: {', '.join(skills)}"
        page.insert_text(fitz.Point(50, y), skills_str, fontsize=9, fontname="helv")
        y += 14
    y += 14

    # 6. Work Experience
    page.insert_text(fitz.Point(50, y), "WORK EXPERIENCE", fontsize=11, fontname="helv", color=(0.1, 0.2, 0.5))
    y += 14
    page.insert_text(fitz.Point(50, y), f"{candidate_data['role_title']} | {candidate_data['experience_duration']}", fontsize=10, fontname="helv")
    y += 13
    for bullet in candidate_data["experience_bullets"]:
        page.insert_text(fitz.Point(60, y), f"- {bullet}", fontsize=8.5, fontname="helv")
        y += 13
    y += 14

    # 7. Projects
    page.insert_text(fitz.Point(50, y), "KEY PROJECTS", fontsize=11, fontname="helv", color=(0.1, 0.2, 0.5))
    y += 14
    for proj in candidate_data["projects"]:
        page.insert_text(fitz.Point(60, y), f"- {proj}", fontsize=8.5, fontname="helv")
        y += 13
    y += 14

    # 8. Certifications
    page.insert_text(fitz.Point(50, y), "CERTIFICATIONS", fontsize=11, fontname="helv", color=(0.1, 0.2, 0.5))
    y += 14
    for cert in candidate_data["certifications"]:
        page.insert_text(fitz.Point(60, y), f"- {cert}", fontsize=8.5, fontname="helv")
        y += 13

    doc.save(file_path)
    doc.close()
    print(f"Generated PDF: {file_path}")


def create_docx_resume(file_path: str, candidate_data: dict):
    """Generates a structured DOCX resume using python-docx."""
    doc = Document()

    # Name Header
    p_name = doc.add_paragraph()
    run_name = p_name.add_run(candidate_data["name"])
    run_name.font.size = 280000  # Large font
    run_name.font.bold = True

    # Contact line
    doc.add_paragraph(
        f"Email: {candidate_data['email']} | Phone: {candidate_data['phone']} | Location: {candidate_data['location']}\n"
        f"LinkedIn: {candidate_data['linkedin']} | GitHub: {candidate_data['github']}"
    )

    # Summary
    doc.add_heading("Professional Summary", level=2)
    doc.add_paragraph(" ".join(candidate_data["summary_lines"]))

    # Education
    doc.add_heading("Education", level=2)
    p_edu = doc.add_paragraph()
    p_edu.add_run(f"{candidate_data['degree']}\n").bold = True
    p_edu.add_run(f"{candidate_data['college']}")

    # Skills
    doc.add_heading("Technical Skills", level=2)
    for cat, skills in candidate_data["skills_dict"].items():
        doc.add_paragraph(f"{cat}: {', '.join(skills)}", style="List Bullet")

    # Experience
    doc.add_heading("Work Experience", level=2)
    p_role = doc.add_paragraph()
    p_role.add_run(f"{candidate_data['role_title']} ({candidate_data['experience_duration']})\n").bold = True
    for bullet in candidate_data["experience_bullets"]:
        doc.add_paragraph(bullet, style="List Bullet")

    # Projects
    doc.add_heading("Key Projects", level=2)
    for proj in candidate_data["projects"]:
        doc.add_paragraph(proj, style="List Bullet")

    # Certifications
    doc.add_heading("Certifications", level=2)
    for cert in candidate_data["certifications"]:
        doc.add_paragraph(cert, style="List Bullet")

    doc.save(file_path)
    print(f"Generated DOCX: {file_path}")


def main():
    # Candidate 1: Alex Morgan - Senior Python Developer (PDF)
    alex_data = {
        "name": "Alex Morgan",
        "email": "alex.morgan.dev@gmail.com",
        "phone": "+1 (555) 234-5678",
        "location": "San Francisco, CA",
        "linkedin": "https://linkedin.com/in/alexmorgandev",
        "github": "https://github.com/alexmorgan-code",
        "degree": "B.Tech in Computer Science and Engineering",
        "college": "California Institute of Technology",
        "role_title": "Senior Software Engineer",
        "experience_duration": "5+ years of experience (2019 - Present)",
        "summary_lines": [
            "Senior Backend and Cloud Software Engineer with 5+ years of experience building scalable",
            "microservices, RESTful APIs, and distributed architectures using Python, FastAPI, and Docker.",
            "Experienced in AWS cloud deployments, PostgreSQL, MongoDB, and CI/CD automation.",
        ],
        "skills_dict": {
            "Programming": ["Python", "JavaScript", "SQL", "TypeScript", "Shell Scripting"],
            "Web Development": ["FastAPI", "Django", "Flask", "Node.js", "REST API", "GraphQL"],
            "Databases": ["PostgreSQL", "MongoDB", "Redis"],
            "Cloud & DevOps": ["AWS", "Docker", "Kubernetes", "CI/CD", "Linux", "Terraform"],
            "Tools": ["Git", "GitHub", "Jira", "Postman", "Agile / Scrum"],
        },
        "experience_bullets": [
            "Architected high-throughput FastAPI microservices serving over 2M requests daily.",
            "Containerized legacy systems using Docker and orchestrated multi-region deployments on AWS EKS.",
            "Optimized PostgreSQL queries and configured Redis caching layer, decreasing latency by 45%.",
            "Mentored junior developers and instituted automated CI/CD pipelines using GitHub Actions.",
        ],
        "projects": [
            "Distributed Event Streaming Platform - Built with Python, Kafka, and Redis to process 50k events/sec.",
            "Cloud Infrastructure Automation Toolkit - Open source CLI using Terraform and AWS SDK.",
        ],
        "certifications": [
            "AWS Certified Solutions Architect Associate",
            "Certified Kubernetes Administrator (CKA)",
        ],
    }
    create_pdf_resume(os.path.join(SAMPLES_DIR, "alex_morgan_senior_python_dev.pdf"), alex_data)

    # Candidate 2: Priya Sharma - Data Scientist (PDF)
    priya_data = {
        "name": "Priya Sharma",
        "email": "priya.sharma.ml@outlook.com",
        "phone": "+91 9876543210",
        "location": "Bengaluru, India",
        "linkedin": "https://linkedin.com/in/priyasharma-ds",
        "github": "https://github.com/priyasharma-ai",
        "degree": "M.Tech in Data Science and Artificial Intelligence",
        "college": "Indian Institute of Technology (IIT) Madras",
        "role_title": "Lead Data Scientist",
        "experience_duration": "4 years of experience (2020 - Present)",
        "summary_lines": [
            "Data Scientist and Machine Learning Engineer specializing in Deep Learning, NLP, and Computer Vision.",
            "Proficient in TensorFlow, PyTorch, Scikit-Learn, and building end-to-end predictive pipelines.",
            "Strong foundation in statistical modeling, exploratory data analysis, and deploying ML models.",
        ],
        "skills_dict": {
            "Programming": ["Python", "R", "SQL"],
            "AI / Machine Learning": ["Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "Scikit-Learn", "NLP", "Pandas", "NumPy", "Computer Vision", "LLMs"],
            "Databases": ["MongoDB", "PostgreSQL", "Snowflake"],
            "Cloud & DevOps": ["AWS", "Docker", "Git"],
            "Tools & Frameworks": ["Power BI", "Tableau", "Excel", "VS Code"],
        },
        "experience_bullets": [
            "Trained and fine-tuned Transformer-based NLP models achieving 94% classification precision.",
            "Developed computer vision pipelines using OpenCV and PyTorch for real-time defect detection.",
            "Engineered predictive churn models with XGBoost, boosting customer retention by 18%.",
            "Collaborated with cross-functional teams to integrate ML models into production REST APIs.",
        ],
        "projects": [
            "Conversational Healthcare Assistant - LLM-powered RAG application using LangChain and Hugging Face.",
            "Customer Lifetime Value Predictor - Advanced statistical ML pipeline using Pandas and Scikit-Learn.",
        ],
        "certifications": [
            "TensorFlow Developer Certificate",
            "Coursera: Deep Learning Specialization by Andrew Ng",
        ],
    }
    create_pdf_resume(os.path.join(SAMPLES_DIR, "priya_sharma_data_scientist.pdf"), priya_data)

    # Candidate 3: David Chen - Full-Stack Engineer (DOCX)
    david_data = {
        "name": "David Chen",
        "email": "david.chen.tech@yahoo.com",
        "phone": "+1 (415) 890-1234",
        "location": "Seattle, WA, USA",
        "linkedin": "https://linkedin.com/in/davidchenfullstack",
        "github": "https://github.com/davidchen-fullstack",
        "degree": "Bachelor of Science in Computer Science",
        "college": "University of Washington",
        "role_title": "Full-Stack Software Engineer",
        "experience_duration": "3+ years of experience (2021 - Present)",
        "summary_lines": [
            "Creative Full-Stack Software Developer with 3+ years of experience building modern web apps.",
            "Skilled in React, Next.js, Node.js, Express, MongoDB, and Tailwind CSS.",
            "Passionate about responsive UI/UX, performant RESTful APIs, and test-driven development.",
        ],
        "skills_dict": {
            "Programming": ["JavaScript", "TypeScript", "Python", "HTML", "CSS"],
            "Web Development": ["React", "Next.js", "Node.js", "Express.js", "Tailwind CSS", "Bootstrap", "Redux", "REST API"],
            "Databases": ["MongoDB", "MySQL", "Firebase"],
            "Cloud & Tools": ["Git", "GitHub", "Docker", "Postman", "Figma", "Jira", "Unit Testing"],
        },
        "experience_bullets": [
            "Engineered responsive frontend interfaces using React, Next.js, and Tailwind CSS for 100k+ MAU.",
            "Built and maintained REST API endpoints using Node.js, Express, and MongoDB.",
            "Integrated secure user authentication using OAuth2 and JWT tokens with Firebase.",
            "Improved frontend loading times by 35% through dynamic code-splitting and asset optimization.",
        ],
        "projects": [
            "E-Commerce SaaS Platform - Full-stack application built with React, Node.js, and Stripe integration.",
            "Collaborative Task Management Board - Real-time Kanban web app using WebSockets and Express.",
        ],
        "certifications": [
            "Meta Certified Frontend Developer",
            "Coursera: Full-Stack Web Development with React Specialization",
        ],
    }
    create_docx_resume(os.path.join(SAMPLES_DIR, "david_chen_fullstack_engineer.docx"), david_data)

    print("\n✅ Successfully created 3 realistic sample resumes in sample_resumes/ directory!")


if __name__ == "__main__":
    main()

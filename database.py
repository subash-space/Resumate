"""
database.py - MongoDB Database Operations and Persistence Layer
Part of RESUMATE – AI-Powered Resume Parser

Features:
- MongoDB connection management via PyMongo and python-dotenv
- Secure credential management (reads from .env)
- Candidate persistence with duplicate prevention (using email)
- Candidate Shortlisting support
- Job Openings management (CRUD)
- Resilient offline fallback: seamlessly persists to uploads/ JSON storage
- Real metrics aggregation across candidates, jobs, and shortlisted talent
"""

import os
import json
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "resumate_db")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "candidates")
MONGO_JOBS_COLLECTION = "jobs"

LOCAL_BACKUP_PATH = os.path.join(os.path.dirname(__file__), "uploads", "candidates_db_backup.json")
LOCAL_JOBS_PATH = os.path.join(os.path.dirname(__file__), "uploads", "jobs_db_backup.json")

DEFAULT_JOBS = [
    {
        "id": "JOB-101",
        "title": "Senior Full-Stack Python Developer",
        "department": "Core Engineering",
        "location": "Remote / Hybrid",
        "min_experience": 3.0,
        "required_skills": ["Python", "FastAPI", "Django", "React", "JavaScript", "TypeScript", "PostgreSQL", "MongoDB", "Docker", "Git"],
        "bonus_skills": ["AWS", "Redis", "GraphQL", "CI/CD", "Agile / Scrum"],
        "description": (
            "We are seeking an experienced Senior Full-Stack Python Developer with at least 3+ years of experience. "
            "Required Skills: Python, FastAPI, Django, React, JavaScript, TypeScript, PostgreSQL, MongoDB, Docker, Git. "
            "Good to have: AWS, Redis, GraphQL, CI/CD, Agile / Scrum. "
            "Responsibilities include architecting high-throughput REST APIs, responsive frontends, and distributed microservices."
        ),
        "status": "Active",
        "created_at": "2026-11-20 10:00:00",
    },
    {
        "id": "JOB-102",
        "title": "Lead Data Scientist / Machine Learning Engineer",
        "department": "AI & Analytics",
        "location": "San Francisco / Bengaluru",
        "min_experience": 4.0,
        "required_skills": ["Python", "TensorFlow", "PyTorch", "Scikit-Learn", "Pandas", "NumPy", "NLP", "Computer Vision", "SQL"],
        "bonus_skills": ["LLMs", "Hugging Face", "AWS", "Docker", "Data Analysis"],
        "description": (
            "Looking for a Lead Data Scientist with 4+ years of experience in Machine Learning, Deep Learning, and statistical modeling. "
            "Core Requirements: Python, TensorFlow, PyTorch, Scikit-Learn, Pandas, NumPy, NLP, Computer Vision, SQL. "
            "Experience with LLMs, Hugging Face, Data Analysis, and deploying ML models on AWS or GCP is highly desirable. "
            "Master's or Bachelor's degree in Computer Science or related quantitative field required."
        ),
        "status": "Active",
        "created_at": "2026-11-22 14:30:00",
    },
    {
        "id": "JOB-103",
        "title": "DevOps & Cloud Infrastructure Architect",
        "department": "Platform Reliability",
        "location": "Seattle / Remote",
        "min_experience": 5.0,
        "required_skills": ["AWS", "Docker", "Kubernetes", "Terraform", "Linux", "CI/CD", "Python", "Shell Scripting", "Git"],
        "bonus_skills": ["Ansible", "Nginx", "System Design", "Microservices"],
        "description": (
            "Hiring a Cloud & DevOps Architect with 5+ years of experience managing scalable cloud environments. "
            "Required: AWS, Docker, Kubernetes, Terraform, Linux, CI/CD, Python, Shell Scripting, Git. "
            "Experience with system design, microservices, Prometheus, Ansible, and Nginx."
        ),
        "status": "Active",
        "created_at": "2026-11-25 09:15:00",
    },
]


class DatabaseManager:
    """
    Manages MongoDB connections, candidate documents, and job openings.
    Provides automatic fallback to local JSON storage if MongoDB daemon is unavailable.
    """

    def __init__(self, uri: str = MONGO_URI, db_name: str = MONGO_DB_NAME, collection_name: str = MONGO_COLLECTION):
        self.uri = uri
        self.db_name = db_name
        self.collection_name = collection_name
        self.client = None
        self.db = None
        self.collection = None
        self.jobs_collection = None
        self.is_connected = False
        self.connection_error = None

        os.makedirs(os.path.dirname(LOCAL_BACKUP_PATH), exist_ok=True)
        self._init_local_jobs()
        self.connect()

    def connect(self) -> Tuple[bool, Optional[str]]:
        """Attempts connection to MongoDB server."""
        try:
            from pymongo import MongoClient

            self.client = MongoClient(self.uri, serverSelectionTimeoutMS=2000)
            self.client.admin.command("ping")

            self.db = self.client[self.db_name]
            self.collection = self.db[self.collection_name]
            self.jobs_collection = self.db[MONGO_JOBS_COLLECTION]

            self.collection.create_index("email", unique=False)
            self.is_connected = True
            self.connection_error = None
            return True, None
        except Exception as e:
            self.is_connected = False
            self.connection_error = str(e)
            return False, str(e)

    # ========================================================================
    # LOCAL STORAGE BACKUP METHODS
    # ========================================================================
    def _read_local_backup(self) -> List[Dict[str, Any]]:
        if not os.path.exists(LOCAL_BACKUP_PATH):
            return []
        try:
            with open(LOCAL_BACKUP_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def _write_local_backup(self, records: List[Dict[str, Any]]) -> bool:
        try:
            with open(LOCAL_BACKUP_PATH, "w", encoding="utf-8") as f:
                json.dump(records, f, indent=2, default=str)
            return True
        except Exception:
            return False

    def _init_local_jobs(self):
        """Initializes default job openings if none exist."""
        if not os.path.exists(LOCAL_JOBS_PATH):
            try:
                with open(LOCAL_JOBS_PATH, "w", encoding="utf-8") as f:
                    json.dump(DEFAULT_JOBS, f, indent=2)
            except Exception:
                pass

    def _read_local_jobs(self) -> List[Dict[str, Any]]:
        if not os.path.exists(LOCAL_JOBS_PATH):
            return DEFAULT_JOBS
        try:
            with open(LOCAL_JOBS_PATH, "r", encoding="utf-8") as f:
                jobs = json.load(f)
                return jobs if jobs else DEFAULT_JOBS
        except Exception:
            return DEFAULT_JOBS

    def _write_local_jobs(self, jobs: List[Dict[str, Any]]) -> bool:
        try:
            with open(LOCAL_JOBS_PATH, "w", encoding="utf-8") as f:
                json.dump(jobs, f, indent=2, default=str)
            return True
        except Exception:
            return False

    # ========================================================================
    # CANDIDATE CRUD OPERATIONS
    # ========================================================================
    def save_candidate(self, candidate_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Saves candidate data to MongoDB or local storage, preventing duplicates."""
        email = candidate_data.get("email", "Not Found")
        candidate_data["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if "is_shortlisted" not in candidate_data:
            candidate_data["is_shortlisted"] = False

        if self.is_connected and self.collection is not None:
            try:
                if email != "Not Found":
                    existing = self.collection.find_one({"email": email})
                    if existing:
                        # Retain shortlist status if present
                        candidate_data["is_shortlisted"] = existing.get("is_shortlisted", candidate_data["is_shortlisted"])
                        self.collection.replace_one({"email": email}, candidate_data)
                        return True, f"Updated existing record for candidate: {candidate_data.get('name', 'Unknown')}"

                if "created_at" not in candidate_data:
                    candidate_data["created_at"] = candidate_data["updated_at"]
                self.collection.insert_one(candidate_data)
                return True, f"Successfully saved candidate '{candidate_data.get('name', 'Unknown')}' to MongoDB."
            except Exception:
                pass

        # Fallback local mode
        records = self._read_local_backup()
        replaced = False
        if email != "Not Found":
            for idx, r in enumerate(records):
                if r.get("email") == email:
                    candidate_data["is_shortlisted"] = r.get("is_shortlisted", candidate_data["is_shortlisted"])
                    records[idx] = candidate_data
                    replaced = True
                    break

        if not replaced:
            if "created_at" not in candidate_data:
                candidate_data["created_at"] = candidate_data["updated_at"]
            records.append(candidate_data)

        self._write_local_backup(records)
        mode = "Local Storage (MongoDB Offline)" if not self.is_connected else "Local Cache"
        return True, f"Saved candidate '{candidate_data.get('name', 'Unknown')}' to {mode}."

    def get_all_candidates(self) -> List[Dict[str, Any]]:
        """Retrieves all candidates."""
        if self.is_connected and self.collection is not None:
            try:
                docs = list(self.collection.find())
                for doc in docs:
                    if "_id" in doc:
                        doc["_id"] = str(doc["_id"])
                return docs
            except Exception:
                pass
        return self._read_local_backup()

    def toggle_shortlist(self, email: str, name: Optional[str] = None) -> Tuple[bool, bool, str]:
        """Toggles candidate shortlisted status. Returns (success, new_status, message)."""
        candidates = self.get_all_candidates()
        target = None
        for c in candidates:
            if (email and email != "Not Found" and c.get("email") == email) or (name and c.get("name") == name):
                target = c
                break

        if not target:
            return False, False, "Candidate not found."

        new_status = not target.get("is_shortlisted", False)
        target["is_shortlisted"] = new_status
        target["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if self.is_connected and self.collection is not None:
            try:
                query = {"email": email} if email != "Not Found" else {"name": name}
                self.collection.update_one(query, {"$set": {"is_shortlisted": new_status, "updated_at": target["updated_at"]}})
                msg = f"Candidate {'Shortlisted ⭐' if new_status else 'Removed from Shortlist'}."
                return True, new_status, msg
            except Exception:
                pass

        records = self._read_local_backup()
        for idx, r in enumerate(records):
            if (email and email != "Not Found" and r.get("email") == email) or (name and r.get("name") == name):
                records[idx]["is_shortlisted"] = new_status
                records[idx]["updated_at"] = target["updated_at"]
                break
        self._write_local_backup(records)
        msg = f"Candidate {'Shortlisted ⭐' if new_status else 'Removed from Shortlist'}."
        return True, new_status, msg

    def get_shortlisted_candidates(self) -> List[Dict[str, Any]]:
        """Returns only candidates marked as shortlisted."""
        all_cands = self.get_all_candidates()
        return [c for c in all_cands if c.get("is_shortlisted", False)]

    def delete_candidate(self, email: str, name: Optional[str] = None) -> Tuple[bool, str]:
        """Deletes candidate."""
        if not email and not name:
            return False, "No identifier provided for deletion."

        if self.is_connected and self.collection is not None:
            try:
                query = {"email": email} if email != "Not Found" else {"name": name}
                res = self.collection.delete_one(query)
                if res.deleted_count > 0:
                    return True, f"Deleted record for '{name or email}' from MongoDB."
            except Exception:
                pass

        records = self._read_local_backup()
        initial_len = len(records)
        if email != "Not Found":
            records = [r for r in records if r.get("email") != email]
        else:
            records = [r for r in records if r.get("name") != name]

        if len(records) < initial_len:
            self._write_local_backup(records)
            return True, f"Deleted record for '{name or email}'."

        return False, f"Candidate '{name or email}' not found."

    def search_candidates(self, query: str = "", skills_filter: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Searches candidates by text query and skill requirements."""
        candidates = self.get_all_candidates()
        results = []

        q_lower = query.strip().lower() if query else ""
        skills_set = set([s.lower() for s in (skills_filter or [])])

        for cand in candidates:
            matches_query = True
            if q_lower:
                name = cand.get("name", "").lower()
                email = cand.get("email", "").lower()
                edu_degree = cand.get("education", {}).get("degree", "").lower()
                edu_college = cand.get("education", {}).get("college", "").lower()
                roles = " ".join(cand.get("experience", {}).get("roles", [])).lower()
                skills_str = " ".join(cand.get("skills", {}).get("all_skills", [])).lower()

                if not (q_lower in name or q_lower in email or q_lower in edu_degree or q_lower in edu_college or q_lower in roles or q_lower in skills_str):
                    matches_query = False

            matches_skills = True
            if skills_set:
                cand_skills = set([s.lower() for s in cand.get("skills", {}).get("all_skills", [])])
                if not skills_set.issubset(cand_skills):
                    matches_skills = False

            if matches_query and matches_skills:
                results.append(cand)

        return results

    # ========================================================================
    # JOBS OPENINGS CRUD
    # ========================================================================
    def get_all_jobs(self) -> List[Dict[str, Any]]:
        """Returns all open jobs."""
        if self.is_connected and self.jobs_collection is not None:
            try:
                docs = list(self.jobs_collection.find())
                if docs:
                    for doc in docs:
                        if "_id" in doc:
                            doc["_id"] = str(doc["_id"])
                    return docs
            except Exception:
                pass
        return self._read_local_jobs()

    def add_job(self, job_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Adds a new job opening."""
        if "id" not in job_data:
            job_data["id"] = f"JOB-{100 + len(self.get_all_jobs()) + 1}"
        job_data["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if self.is_connected and self.jobs_collection is not None:
            try:
                self.jobs_collection.insert_one(job_data)
                return True, f"Successfully created job '{job_data.get('title')}'."
            except Exception:
                pass

        jobs = self._read_local_jobs()
        jobs.append(job_data)
        self._write_local_jobs(jobs)
        return True, f"Created job '{job_data.get('title')}'."

    # ========================================================================
    # STATS AGGREGATION
    # ========================================================================
    def get_database_stats(self) -> Dict[str, Any]:
        """Aggregates real statistics across candidates and jobs."""
        candidates = self.get_all_candidates()
        jobs = self.get_all_jobs()
        total_candidates = len(candidates)
        total_jobs = len(jobs)
        shortlisted_count = sum(1 for c in candidates if c.get("is_shortlisted", False))

        if total_candidates == 0:
            return {
                "total_candidates": 0,
                "total_jobs": total_jobs,
                "resumes_screened": 0,
                "shortlisted_count": 0,
                "skills_frequency": {},
                "avg_completeness": 0.0,
                "top_skills": [],
                "is_mongo_online": self.is_connected,
            }

        skills_freq: Dict[str, int] = {}
        total_completeness = 0.0

        for cand in candidates:
            total_completeness += cand.get("completeness_score", 0.0)
            skills = cand.get("skills", {}).get("all_skills", [])
            for s in skills:
                skills_freq[s] = skills_freq.get(s, 0) + 1

        top_skills = sorted(skills_freq.items(), key=lambda x: x[1], reverse=True)
        avg_comp = round(total_completeness / total_candidates, 1)

        return {
            "total_candidates": total_candidates,
            "total_jobs": total_jobs,
            "resumes_screened": total_candidates,
            "shortlisted_count": shortlisted_count,
            "skills_frequency": skills_freq,
            "avg_completeness": avg_comp,
            "top_skills": top_skills[:10],
            "is_mongo_online": self.is_connected,
        }


# Global singleton instance
db_manager = DatabaseManager()

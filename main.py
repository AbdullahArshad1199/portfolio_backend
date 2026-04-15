from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from contextlib import asynccontextmanager
import os
import time
import jwt
import smtplib
from sqlalchemy import text

from database import engine, get_db
import crud
import models
import schemas
import database
from emailer import send_contact_email

models.Base.metadata.create_all(bind=engine)

def ensure_sort_order_columns():
    # Lightweight sqlite migration for existing DBs
    with engine.begin() as conn:
        def has_col(table: str, col: str) -> bool:
            rows = conn.execute(text(f"PRAGMA table_info({table})")).fetchall()
            return any(r[1] == col for r in rows)

        for table in ["projects", "skills", "experience"]:
            if not has_col(table, "sort_order"):
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN sort_order INTEGER DEFAULT 0"))
                # Keep existing order stable (older items lower, newer higher)
                conn.execute(text(f"UPDATE {table} SET sort_order = id WHERE sort_order = 0 OR sort_order IS NULL"))

# Seed data function
def seed_data():
    db = database.SessionLocal()
    try:
        if not crud.get_projects(db):
            # Add all projects
            projects = [
                schemas.ProjectCreate(
                    title="OBE System for University",
                    description="Outcome-Based Education system for managing student courses, assessments, learning outcomes, and results. Tracks student progress against predefined learning objectives with comprehensive reporting and analytics.",
                    tech_stack="FastAPI, Next.js, PostgreSQL, React, Tailwind CSS",
                    github_link="https://github.com/AbdullahArshad1199",
                    live_link="https://github.com/AbdullahArshad1199",
                    image_url="https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=800&h=600&fit=crop&q=80"
                ),
                schemas.ProjectCreate(
                    title="Restaurant Management & POS System",
                    description="Full-stack application for managing restaurant orders, menu items, inventory, and payments. Features real-time order tracking, billing, comprehensive reporting, and seamless payment processing.",
                    tech_stack="FastAPI, Next.js, PostgreSQL, Tailwind CSS, React",
                    github_link="https://github.com/AbdullahArshad1199",
                    live_link="https://github.com/AbdullahArshad1199",
                    image_url="https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=800&h=600&fit=crop&q=80"
                ),
                schemas.ProjectCreate(
                    title="Med_Care Management & POS System",
                    description="Medical store management system with inventory tracking, billing, prescription management, and sales reporting. Streamlines operations for pharmacies and medical stores with automated workflows.",
                    tech_stack="FastAPI, Next.js, PostgreSQL, React, Tailwind CSS",
                    github_link="https://github.com/AbdullahArshad1199",
                    live_link="https://github.com/AbdullahArshad1199",
                    image_url="https://images.unsplash.com/photo-1587854692152-cbe660dbde88?w=800&h=600&fit=crop&q=80"
                ),
                schemas.ProjectCreate(
                    title="Personal Portfolio Website",
                    description="Modern, fully animated personal developer portfolio showcasing projects, skills, and experience. Built with cutting-edge technologies and smooth animations.",
                    tech_stack="Next.js, FastAPI, PostgreSQL, Tailwind CSS, Framer Motion",
                    github_link="https://github.com/AbdullahArshad1199",
                    live_link="https://github.com/AbdullahArshad1199",
                    image_url="https://images.unsplash.com/photo-1467232004584-a241de8bcf5d?w=800&h=600&fit=crop&q=80"
                ),
                schemas.ProjectCreate(
                    title="AI Desk Application",
                    description="An intelligent AI agent application using OpenAI Agent SDK. Features conversational AI, task automation, and intelligent assistance for various workflows.",
                    tech_stack="Python, OpenAI Agent SDK, FastAPI, Next.js, PostgreSQL",
                    github_link="https://github.com/AbdullahArshad1199",
                    live_link="https://github.com/AbdullahArshad1199",
                    image_url="https://images.unsplash.com/photo-1677442136019-21780ecad995?w=800&h=600&fit=crop&q=80"
                ),
                schemas.ProjectCreate(
                    title="Banking Site",
                    description="Full-stack banking website with secure account management, transaction processing, balance inquiries, fund transfers, and comprehensive financial reporting.",
                    tech_stack="FastAPI, Next.js, PostgreSQL, React, JWT Authentication",
                    github_link="https://github.com/AbdullahArshad1199",
                    live_link="https://github.com/AbdullahArshad1199",
                    image_url="https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800&h=600&fit=crop&q=80"
                ),
                schemas.ProjectCreate(
                    title="ML Models",
                    description="Various machine learning models for prediction and analysis. Includes regression models, classification algorithms, and data analysis tools for different use cases.",
                    tech_stack="Python, scikit-learn, TensorFlow, Pandas, NumPy, Jupyter",
                    github_link="https://github.com/AbdullahArshad1199",
                    live_link="https://github.com/AbdullahArshad1199",
                    image_url="https://images.unsplash.com/photo-1555949963-aa79dcee981c?w=800&h=600&fit=crop&q=80"
                ),
                schemas.ProjectCreate(
                    title="Student Placement System",
                    description="System to manage student placements and internships. Features job posting, application tracking, resume management, and company-student matching algorithms.",
                    tech_stack="FastAPI, Next.js, PostgreSQL, React, Tailwind CSS",
                    github_link="https://github.com/AbdullahArshad1199",
                    live_link="https://github.com/AbdullahArshad1199",
                    image_url="https://images.unsplash.com/photo-1521737604893-d14cc237f11d?w=800&h=600&fit=crop&q=80"
                ),
                schemas.ProjectCreate(
                    title="Ham/Spam Detection",
                    description="Machine learning project for email spam detection using natural language processing. Classifies emails as ham (legitimate) or spam with high accuracy using various ML algorithms.",
                    tech_stack="Python, scikit-learn, NLTK, Pandas, NumPy, Jupyter",
                    github_link="https://github.com/AbdullahArshad1199",
                    live_link="https://github.com/AbdullahArshad1199",
                    image_url="https://images.unsplash.com/photo-1577563908411-5077b6dc7624?w=800&h=600&fit=crop&q=80"
                ),
            ]
            for p in projects:
                crud.create_project(db, p)

        if not crud.get_skills(db):
            # Add technical skills
            skills = [
                # Backend Frameworks
                schemas.SkillCreate(name="FastAPI", category="Backend", icon="Server"),
                schemas.SkillCreate(name="Django", category="Backend", icon="Code"),
                schemas.SkillCreate(name="Flask", category="Backend", icon="Zap"),
                # Frontend
                schemas.SkillCreate(name="Next.js (with AI)", category="Frontend", icon="Layout"),
                # Databases
                schemas.SkillCreate(name="PostgreSQL", category="Database", icon="Database"),
                schemas.SkillCreate(name="SQLite", category="Database", icon="Database"),
                schemas.SkillCreate(name="SQL", category="Database", icon="Database"),
                # Tools
                schemas.SkillCreate(name="Docker", category="Tools", icon="Box"),
                schemas.SkillCreate(name="Cursor", category="Tools", icon="Terminal"),
                schemas.SkillCreate(name="Git", category="Tools", icon="GitBranch"),
            ]
            for s in skills:
                crud.create_skill(db, s)

        if not crud.get_experience(db):
            experience = [
                schemas.ExperienceCreate(
                    title="Full Stack Web Developer",
                    company="FISTA SOLUTION",
                    period="2025 - 2026",
                    description="Lead developer for high-traffic SaaS applications using FastAPI and React.",
                    type="work",
                ),
                schemas.ExperienceCreate(
                    title="Web Developer",
                    company="THE RANKING GEEKS",
                    period="2024 - 2025",
                    description="Developed custom websites and e-commerce platforms for diverse clients.",
                    type="work",
                ),
                schemas.ExperienceCreate(
                    title="B.Sc. Software Engineering",
                    company="Tech University",
                    period="2015 - 2019",
                    description="Graduated with honors, focusing on software engineering and data structures.",
                    type="education",
                ),
            ]
            for item in experience:
                crud.create_experience_item(db, item)
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    ensure_sort_order_columns()
    seed_data()
    yield
    # Shutdown (if needed)

app = FastAPI(title="Portfolio API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer(auto_error=False)

def _admin_settings():
    username = os.getenv("ADMIN_USERNAME", "admin")
    password = os.getenv("ADMIN_PASSWORD", "admin123")
    secret = os.getenv("JWT_SECRET", "change-me-in-production")
    issuer = os.getenv("JWT_ISSUER", "portfolio-api")
    ttl_seconds = int(os.getenv("JWT_TTL_SECONDS", "86400"))
    return username, password, secret, issuer, ttl_seconds

def _create_token():
    _, _, secret, issuer, ttl_seconds = _admin_settings()
    now = int(time.time())
    payload = {
        "sub": "admin",
        "iss": issuer,
        "iat": now,
        "exp": now + ttl_seconds,
    }
    return jwt.encode(payload, secret, algorithm="HS256")

def require_admin(creds: HTTPAuthorizationCredentials = Depends(security)):
    if not creds or not creds.credentials:
        raise HTTPException(status_code=401, detail="Not authenticated")
    _, _, secret, issuer, _ = _admin_settings()
    try:
        payload = jwt.decode(creds.credentials, secret, algorithms=["HS256"], options={"require": ["exp", "iat"]})
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    if payload.get("sub") != "admin" or payload.get("iss") != issuer:
        raise HTTPException(status_code=401, detail="Invalid token")
    return True

@app.post("/auth/login", response_model=schemas.Token)
def admin_login(body: schemas.AdminLogin):
    username, password, _, _, _ = _admin_settings()
    if body.username != username or body.password != password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return schemas.Token(access_token=_create_token())

@app.get("/projects", response_model=List[schemas.Project])
def read_projects(db: Session = Depends(get_db)):
    projects = crud.get_projects(db)
    return projects

@app.post("/projects", response_model=schemas.Project)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    return crud.create_project(db, project)

@app.put("/projects/{project_id}", response_model=schemas.Project)
def update_project(project_id: int, project: schemas.ProjectCreate, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    updated = crud.update_project(db, project_id, project)
    if not updated:
        raise HTTPException(status_code=404, detail="Project not found")
    return updated

@app.delete("/projects/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    ok = crud.delete_project(db, project_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"ok": True}

@app.post("/projects/reorder")
def reorder_projects(body: schemas.ReorderRequest, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    crud.reorder_projects(db, body.ids)
    return {"ok": True}

@app.get("/skills", response_model=List[schemas.Skill])
def read_skills(db: Session = Depends(get_db)):
    skills = crud.get_skills(db)
    return skills

@app.post("/skills", response_model=schemas.Skill)
def create_skill(skill: schemas.SkillCreate, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    return crud.create_skill(db, skill)

@app.put("/skills/{skill_id}", response_model=schemas.Skill)
def update_skill(skill_id: int, skill: schemas.SkillCreate, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    updated = crud.update_skill(db, skill_id, skill)
    if not updated:
        raise HTTPException(status_code=404, detail="Skill not found")
    return updated

@app.delete("/skills/{skill_id}")
def delete_skill(skill_id: int, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    ok = crud.delete_skill(db, skill_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Skill not found")
    return {"ok": True}

@app.post("/skills/reorder")
def reorder_skills(body: schemas.ReorderRequest, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    crud.reorder_skills(db, body.ids)
    return {"ok": True}

@app.get("/experience", response_model=List[schemas.Experience])
def read_experience(db: Session = Depends(get_db)):
    return crud.get_experience(db)

@app.post("/experience", response_model=schemas.Experience)
def create_experience(item: schemas.ExperienceCreate, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    return crud.create_experience_item(db, item)

@app.put("/experience/{exp_id}", response_model=schemas.Experience)
def update_experience(exp_id: int, item: schemas.ExperienceCreate, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    updated = crud.update_experience_item(db, exp_id, item)
    if not updated:
        raise HTTPException(status_code=404, detail="Experience not found")
    return updated

@app.delete("/experience/{exp_id}")
def delete_experience(exp_id: int, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    ok = crud.delete_experience_item(db, exp_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Experience not found")
    return {"ok": True}

@app.post("/experience/reorder")
def reorder_experience(body: schemas.ReorderRequest, db: Session = Depends(get_db), _: bool = Depends(require_admin)):
    crud.reorder_experience(db, body.ids)
    return {"ok": True}

@app.post("/contact", response_model=schemas.ContactMessage)
def create_contact(
    message: schemas.ContactMessageCreate,
    db: Session = Depends(get_db),
):
    created = crud.create_contact_message(db, message)
    try:
        sent = send_contact_email(
            name=message.name,
            email=message.email,
            message=message.message,
            raise_on_error=True,
        )
        if not sent:
            raise HTTPException(status_code=500, detail="Email not sent (SMTP not configured)")
    except HTTPException:
        raise
    except smtplib.SMTPAuthenticationError as e:
        # Gmail commonly returns 535 "Username and Password not accepted" when App Passwords aren't used
        # or SMTP_USER doesn't match the account that generated the app password.
        raise HTTPException(
            status_code=502,
            detail=(
                "Gmail SMTP authentication failed. "
                "Use a Google App Password for SMTP_PASSWORD, enable 2-Step Verification, "
                "and ensure SMTP_USER is the same Gmail account that created the app password. "
                f"SMTP response: {getattr(e, 'smtp_code', None)} {getattr(e, 'smtp_error', b'').decode(errors='ignore')}".strip()
            ),
        )
    except smtplib.SMTPException as e:
        raise HTTPException(status_code=502, detail=f"Email delivery failed (SMTP error): {e}")
    except Exception:
        # Message is already saved, but email delivery failed.
        raise HTTPException(status_code=502, detail="Email delivery failed (SMTP error)")
    return created


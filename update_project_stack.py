"""
Script to update project tech stack in the database.
Run: python update_project_stack.py
"""

import sqlite3
import os

DB_PATH = "portfolio.db"

def view_projects(conn):
    """View all projects with their current tech stacks."""
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, tech_stack FROM projects ORDER BY id")
    projects = cursor.fetchall()
    
    if not projects:
        print("\n[INFO] No projects found in database.")
        return []
    
    print("\n" + "=" * 70)
    print("CURRENT PROJECTS")
    print("=" * 70)
    for project in projects:
        project_id, title, tech_stack = project
        print(f"\nID: {project_id}")
        print(f"Title: {title}")
        print(f"Tech Stack: {tech_stack}")
        print("-" * 70)
    
    return projects

def update_project_stack(conn):
    """Update tech stack for a project."""
    projects = view_projects(conn)
    
    if not projects:
        return
    
    try:
        project_id = int(input("\nEnter project ID to update: "))
        cursor = conn.cursor()
        cursor.execute("SELECT title, tech_stack FROM projects WHERE id = ?", (project_id,))
        project = cursor.fetchone()
        
        if not project:
            print("[ERROR] Project not found!")
            return
        
        title, current_stack = project
        print(f"\nCurrent Tech Stack: {current_stack}")
        print("\nEnter new tech stack (comma-separated):")
        print("Example: FastAPI, Next.js, PostgreSQL, React, Tailwind CSS")
        new_stack = input("New Tech Stack: ").strip()
        
        if not new_stack:
            print("[ERROR] Tech stack cannot be empty!")
            return
        
        cursor.execute(
            "UPDATE projects SET tech_stack = ? WHERE id = ?",
            (new_stack, project_id)
        )
        conn.commit()
        print(f"\n[SUCCESS] Updated tech stack for '{title}'")
        print(f"New Tech Stack: {new_stack}")
        
    except ValueError:
        print("[ERROR] Please enter a valid number!")
    except Exception as e:
        print(f"[ERROR] Failed to update: {e}")

def main():
    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Database file '{DB_PATH}' not found!")
        print("Make sure you're running this from the backend directory.")
        return
    
    conn = sqlite3.connect(DB_PATH)
    try:
        update_project_stack(conn)
    finally:
        conn.close()

if __name__ == "__main__":
    main()

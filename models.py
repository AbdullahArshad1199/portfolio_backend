from sqlalchemy import Column, Integer, String, Text
from database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    sort_order = Column(Integer, default=0, index=True)
    title = Column(String, index=True)
    description = Column(Text)
    tech_stack = Column(String)  # Comma-separated or JSON string
    github_link = Column(String, nullable=True)
    live_link = Column(String, nullable=True)
    image_url = Column(String, nullable=True)

class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    sort_order = Column(Integer, default=0, index=True)
    name = Column(String, index=True)
    category = Column(String)  # Frontend, Backend, etc.
    icon = Column(String, nullable=True) # Lucide icon name or URL

class ContactMessage(Base):
    __tablename__ = "contact_messages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String)
    message = Column(Text)


class Experience(Base):
    __tablename__ = "experience"

    id = Column(Integer, primary_key=True, index=True)
    sort_order = Column(Integer, default=0, index=True)
    title = Column(String, index=True)
    company = Column(String, index=True)
    period = Column(String)
    description = Column(Text)
    type = Column(String)  # work | education (or similar)


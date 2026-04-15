from pydantic import BaseModel
from typing import Optional, List

class ProjectBase(BaseModel):
    title: str
    description: str
    tech_stack: str
    github_link: Optional[str] = None
    live_link: Optional[str] = None
    image_url: Optional[str] = None

class ProjectCreate(ProjectBase):
    pass

class Project(ProjectBase):
    id: int
    sort_order: int = 0

    class Config:
        from_attributes = True

class SkillBase(BaseModel):
    name: str
    category: str
    icon: Optional[str] = None

class SkillCreate(SkillBase):
    pass

class Skill(SkillBase):
    id: int
    sort_order: int = 0

    class Config:
        from_attributes = True

class ContactMessageBase(BaseModel):
    name: str
    email: str
    message: str

class ContactMessageCreate(ContactMessageBase):
    pass

class ContactMessage(ContactMessageBase):
    id: int

    class Config:
        from_attributes = True


class ExperienceBase(BaseModel):
    title: str
    company: str
    period: str
    description: str
    type: str  # work | education


class ExperienceCreate(ExperienceBase):
    pass


class Experience(ExperienceBase):
    id: int
    sort_order: int = 0

    class Config:
        from_attributes = True


class AdminLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ReorderRequest(BaseModel):
    ids: List[int]


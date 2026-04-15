from sqlalchemy.orm import Session
import models, schemas

def get_projects(db: Session):
    return db.query(models.Project).order_by(models.Project.sort_order.desc(), models.Project.id.desc()).all()

def get_project(db: Session, project_id: int):
    return db.query(models.Project).filter(models.Project.id == project_id).first()

def create_project(db: Session, project: schemas.ProjectCreate):
    db_project = models.Project(**project.model_dump())
    # default to "top" of list
    max_order = db.query(models.Project.sort_order).order_by(models.Project.sort_order.desc()).first()
    db_project.sort_order = (max_order[0] if max_order else 0) + 1
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

def update_project(db: Session, project_id: int, project: schemas.ProjectCreate):
    db_project = get_project(db, project_id)
    if not db_project:
        return None
    for key, value in project.model_dump().items():
        setattr(db_project, key, value)
    db.commit()
    db.refresh(db_project)
    return db_project

def delete_project(db: Session, project_id: int):
    db_project = get_project(db, project_id)
    if not db_project:
        return False
    db.delete(db_project)
    db.commit()
    return True

def reorder_projects(db: Session, ids: list[int]):
    # First id should be highest (top)
    n = len(ids)
    for idx, pid in enumerate(ids):
        db.query(models.Project).filter(models.Project.id == pid).update({"sort_order": n - idx})
    db.commit()

def get_skills(db: Session):
    return db.query(models.Skill).order_by(models.Skill.sort_order.desc(), models.Skill.id.desc()).all()

def get_skill(db: Session, skill_id: int):
    return db.query(models.Skill).filter(models.Skill.id == skill_id).first()

def create_skill(db: Session, skill: schemas.SkillCreate):
    db_skill = models.Skill(**skill.model_dump())
    max_order = db.query(models.Skill.sort_order).order_by(models.Skill.sort_order.desc()).first()
    db_skill.sort_order = (max_order[0] if max_order else 0) + 1
    db.add(db_skill)
    db.commit()
    db.refresh(db_skill)
    return db_skill

def update_skill(db: Session, skill_id: int, skill: schemas.SkillCreate):
    db_skill = get_skill(db, skill_id)
    if not db_skill:
        return None
    for key, value in skill.model_dump().items():
        setattr(db_skill, key, value)
    db.commit()
    db.refresh(db_skill)
    return db_skill

def delete_skill(db: Session, skill_id: int):
    db_skill = get_skill(db, skill_id)
    if not db_skill:
        return False
    db.delete(db_skill)
    db.commit()
    return True

def reorder_skills(db: Session, ids: list[int]):
    n = len(ids)
    for idx, sid in enumerate(ids):
        db.query(models.Skill).filter(models.Skill.id == sid).update({"sort_order": n - idx})
    db.commit()


def get_experience(db: Session):
    return db.query(models.Experience).order_by(models.Experience.sort_order.desc(), models.Experience.id.desc()).all()

def get_experience_item(db: Session, exp_id: int):
    return db.query(models.Experience).filter(models.Experience.id == exp_id).first()

def create_experience_item(db: Session, item: schemas.ExperienceCreate):
    db_item = models.Experience(**item.model_dump())
    max_order = db.query(models.Experience.sort_order).order_by(models.Experience.sort_order.desc()).first()
    db_item.sort_order = (max_order[0] if max_order else 0) + 1
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def update_experience_item(db: Session, exp_id: int, item: schemas.ExperienceCreate):
    db_item = get_experience_item(db, exp_id)
    if not db_item:
        return None
    for key, value in item.model_dump().items():
        setattr(db_item, key, value)
    db.commit()
    db.refresh(db_item)
    return db_item

def delete_experience_item(db: Session, exp_id: int):
    db_item = get_experience_item(db, exp_id)
    if not db_item:
        return False
    db.delete(db_item)
    db.commit()
    return True

def reorder_experience(db: Session, ids: list[int]):
    n = len(ids)
    for idx, eid in enumerate(ids):
        db.query(models.Experience).filter(models.Experience.id == eid).update({"sort_order": n - idx})
    db.commit()

def create_contact_message(db: Session, message: schemas.ContactMessageCreate):
    db_message = models.ContactMessage(**message.model_dump())
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message


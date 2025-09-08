from sqlalchemy.orm import Session
from . import models, schemas

def get_startup(db: Session, startup_id: int):
    return db.query(models.Startup).filter(models.Startup.id == startup_id).first()

def get_startup_by_filename(db: Session, filename: str):
    return db.query(models.Startup).filter(models.Startup.filename == filename).first()

def get_startups(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Startup).offset(skip).limit(limit).all()

def create_startup(db: Session, startup: schemas.StartupCreate):
    db_startup = models.Startup(filename=startup.filename, analysis=startup.analysis)
    db.add(db_startup)
    db.commit()
    db.refresh(db_startup)
    return db_startup

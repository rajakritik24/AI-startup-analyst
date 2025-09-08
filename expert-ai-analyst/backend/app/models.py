from sqlalchemy import Column, Integer, String, JSON
from .database import Base

class Startup(Base):
    __tablename__ = "startups"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, unique=True, index=True)
    analysis = Column(JSON)

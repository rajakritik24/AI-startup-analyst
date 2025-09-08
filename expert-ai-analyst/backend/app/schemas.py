from pydantic import BaseModel
from typing import Dict, Any

class StartupBase(BaseModel):
    filename: str

class StartupCreate(StartupBase):
    analysis: Dict[str, Any]

class Startup(StartupBase):
    id: int
    analysis: Dict[str, Any]

    class Config:
        orm_mode = True

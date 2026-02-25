from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from datetime import datetime

class ModelBase(BaseModel):
    name: str

class ModelCreate(ModelBase):
    pass

class ModelRead(ModelBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class VersionRead(BaseModel):
    id: int
    version: int
    model_name: str
    metrics: Dict[str, Any]
    parameters: Dict[str, Any]
    tags: List[str] = []
    created_at: datetime
    
    class Config:
        from_attributes = True

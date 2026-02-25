from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class DBModel(Base):
    __tablename__ = "models"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)  # например: "mlds_1/ranker"
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    versions = relationship("DBModelVersion", back_populates="model")

class DBModelVersion(Base):
    __tablename__ = "model_versions"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("models.id"))
    version = Column(Integer)  # 1, 2, 3...
    
    # Путь к файлу на диске
    storage_path = Column(String)
    
    # Метаданные (JSON)
    metrics = Column(JSON, default={})     # {"accuracy": 0.95}
    parameters = Column(JSON, default={})  # {"batch_size": 32}
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    model = relationship("DBModel", back_populates="versions")
    tags = relationship("DBTag", back_populates="version")

class DBTag(Base):
    __tablename__ = "tags"
    
    name = Column(String, primary_key=True)  # "production", "staging"
    version_id = Column(Integer, ForeignKey("model_versions.id"), primary_key=True)
    
    version = relationship("DBModelVersion", back_populates="tags")

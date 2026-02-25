import json
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from database import engine, Base, get_db
import models
import schemas
import storage

# Создаем таблицы при старте
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ML Model Registry MVP")

@app.get("/")
def root():
    return {
        "message": "ML Model Registry MVP",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "models": "/models"
        }
    }

@app.post("/models", response_model=schemas.ModelRead)
def create_model(model: schemas.ModelCreate, db: Session = Depends(get_db)):
    db_model = db.query(models.DBModel).filter(models.DBModel.name == model.name).first()
    if db_model:
        raise HTTPException(status_code=400, detail="Model already exists")
    
    new_model = models.DBModel(name=model.name)
    db.add(new_model)
    db.commit()
    db.refresh(new_model)
    return new_model

@app.post("/models/{model_name:path}/versions")
def create_version(
    model_name: str,
    metrics: str = Form("{}"),
    parameters: str = Form("{}"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # 1. Проверяем существование модели
    db_model = db.query(models.DBModel).filter(models.DBModel.name == model_name).first()
    if not db_model:
        raise HTTPException(status_code=404, detail="Model not found. Register it first.")

    # 2. Вычисляем новую версию (Auto-increment)
    last_ver = db.query(models.DBModelVersion)\
                 .filter(models.DBModelVersion.model_id == db_model.id)\
                 .order_by(desc(models.DBModelVersion.version))\
                 .first()
    new_version_num = (last_ver.version + 1) if last_ver else 1

    # 3. Сохраняем файл физически
    file_path = storage.save_artifact(model_name, new_version_num, file)

    # 4. Сохраняем метаданные в БД
    db_version = models.DBModelVersion(
        model_id=db_model.id,
        version=new_version_num,
        storage_path=file_path,
        metrics=json.loads(metrics),
        parameters=json.loads(parameters)
    )
    db.add(db_version)
    db.commit()
    
    return {"status": "ok", "version": new_version_num, "path": file_path}

@app.put("/models/{model_name:path}/versions/{version_id}/tags/{tag_name}")
def set_tag(model_name: str, version_id: int, tag_name: str, db: Session = Depends(get_db)):
    # Находим конкретную версию
    version = db.query(models.DBModelVersion).filter(models.DBModelVersion.id == version_id).first()
    if not version:
        raise HTTPException(404, "Version not found")
        
    # Логика уникальности: если тег 'production', снимаем его с других версий этой модели
    # (Упрощенная логика для MVP)
    existing_tags = db.query(models.DBTag).filter(models.DBTag.name == tag_name).all()
    for tag in existing_tags:
        # Проверяем, принадлежит ли тег той же модели
        if tag.version.model_id == version.model_id:
            db.delete(tag)
            
    new_tag = models.DBTag(name=tag_name, version_id=version_id)
    db.add(new_tag)
    db.commit()
    return {"status": "assigned", "tag": tag_name, "version": version.version}

@app.get("/models/{model_name:path}/{stage}/download")
def download_model(model_name: str, stage: str, db: Session = Depends(get_db)):
    # Ищем модель
    db_model = db.query(models.DBModel).filter(models.DBModel.name == model_name).first()
    if not db_model:
        raise HTTPException(404, "Model not found")

    # Ищем версию по тегу (stage)
    tag = db.query(models.DBTag)\
            .join(models.DBModelVersion)\
            .filter(models.DBTag.name == stage, models.DBModelVersion.model_id == db_model.id)\
            .first()
            
    if not tag:
        raise HTTPException(404, f"No version found with tag {stage}")
    
    file_path = storage.get_artifact_path(tag.version.storage_path)
    if not file_path:
        raise HTTPException(404, "Artifact file not found")
    
    return FileResponse(file_path, filename=f"{model_name}_{stage}.pkl")

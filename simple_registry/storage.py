import os
import shutil
from fastapi import UploadFile

STORAGE_ROOT = "./model_store"

def save_artifact(model_name: str, version: int, file: UploadFile) -> str:
    # Создаем структуру: ./model_store/my_model/v1/model.pkl
    directory = os.path.join(STORAGE_ROOT, model_name, f"v{version}")
    os.makedirs(directory, exist_ok=True)
    
    file_path = os.path.join(directory, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    return file_path

def get_artifact_path(path: str):
    if os.path.exists(path):
        return path
    return None

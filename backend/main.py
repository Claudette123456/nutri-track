from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel
import os
import shutil
from uuid import uuid4

from models import Meal, get_db, init_db
from vision_service import analyze_food_image

app = FastAPI(title="NutriTrack API", version="1.0.0")

# CORS pour le frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En prod, spécifier le domaine exact
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dossier pour stocker les images
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

class MealResponse(BaseModel):
    id: int
    image_path: Optional[str]
    description: Optional[str]
    calories: float
    proteins: float
    carbs: float
    fats: float
    created_at: str
    meal_type: str

class StatsResponse(BaseModel):
    period: str
    total_calories: float
    total_proteins: float
    total_carbs: float
    total_fats: float
    meal_count: int

@app.on_event("startup")
async def startup():
    init_db()

@app.post("/api/meals", response_model=MealResponse)
async def create_meal(
    meal_type: str = "other",
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Crée un nouveau repas à partir d'une photo.
    """
    # Sauvegarder l'image
    file_ext = os.path.splitext(image.filename)[1] or ".jpg"
    filename = f"{uuid4()}{file_ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
    
    # Analyser l'image
    analysis = await analyze_food_image(file_path)
    
    # Créer l'entrée en DB
    meal = Meal(
        image_path=f"/uploads/{filename}",
        description=analysis.get("description"),
        calories=analysis.get("calories", 0),
        proteins=analysis.get("proteins", 0),
        carbs=analysis.get("carbs", 0),
        fats=analysis.get("fats", 0),
        meal_type=meal_type
    )
    
    db.add(meal)
    db.commit()
    db.refresh(meal)
    
    return meal.to_dict()

@app.get("/api/meals", response_model=List[MealResponse])
async def get_meals(
    skip: int = 0,
    limit: int = 100,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Récupère la liste des repas.
    """
    query = db.query(Meal)
    
    if date_from:
        query = query.filter(Meal.created_at >= datetime.fromisoformat(date_from))
    if date_to:
        query = query.filter(Meal.created_at <= datetime.fromisoformat(date_to))
    
    meals = query.order_by(Meal.created_at.desc()).offset(skip).limit(limit).all()
    return [meal.to_dict() for meal in meals]

@app.delete("/api/meals/{meal_id}")
async def delete_meal(meal_id: int, db: Session = Depends(get_db)):
    """
    Supprime un repas.
    """
    meal = db.query(Meal).filter(Meal.id == meal_id).first()
    if not meal:
        raise HTTPException(status_code=404, detail="Repas non trouvé")
    
    # Supprimer l'image si elle existe
    if meal.image_path:
        image_path = meal.image_path.replace("/uploads/", "")
        full_path = os.path.join(UPLOAD_DIR, image_path)
        if os.path.exists(full_path):
            os.remove(full_path)
    
    db.delete(meal)
    db.commit()
    
    return {"message": "Repas supprimé"}

@app.get("/api/stats/{period}", response_model=StatsResponse)
async def get_stats(period: str, db: Session = Depends(get_db)):
    """
    Récupère les statistiques pour une période.
    Period: daily, weekly, monthly, yearly
    """
    now = datetime.utcnow()
    
    if period == "daily":
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        period_label = start_date.strftime("%Y-%m-%d")
    elif period == "weekly":
        start_date = now - timedelta(days=now.weekday())
        start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
        period_label = f"Semaine du {start_date.strftime('%d/%m')}"
    elif period == "monthly":
        start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        period_label = start_date.strftime("%B %Y")
    elif period == "yearly":
        start_date = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        period_label = start_date.strftime("%Y")
    else:
        raise HTTPException(status_code=400, detail="Période invalide")
    
    meals = db.query(Meal).filter(Meal.created_at >= start_date).all()
    
    total_calories = sum(meal.calories for meal in meals)
    total_proteins = sum(meal.proteins for meal in meals)
    total_carbs = sum(meal.carbs for meal in meals)
    total_fats = sum(meal.fats for meal in meals)
    
    return {
        "period": period_label,
        "total_calories": round(total_calories, 1),
        "total_proteins": round(total_proteins, 1),
        "total_carbs": round(total_carbs, 1),
        "total_fats": round(total_fats, 1),
        "meal_count": len(meals)
    }

@app.get("/api/stats/history")
async def get_stats_history(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Récupère l'historique des calories sur X jours.
    """
    from sqlalchemy import func
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    results = db.query(
        func.date(Meal.created_at).label('date'),
        func.sum(Meal.calories).label('calories'),
        func.sum(Meal.proteins).label('proteins')
    ).filter(
        Meal.created_at >= start_date
    ).group_by(
        func.date(Meal.created_at)
    ).all()
    
    return [
        {
            "date": str(r.date),
            "calories": round(r.calories or 0, 1),
            "proteins": round(r.proteins or 0, 1)
        }
        for r in results
    ]

@app.get("/health")
async def health_check():
    return {"status": "ok"}

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./nutri_track.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Meal(Base):
    __tablename__ = "meals"
    
    id = Column(Integer, primary_key=True, index=True)
    image_path = Column(String, nullable=True)  # Chemin de l'image stockée
    description = Column(Text, nullable=True)  # Description textuelle de l'image
    calories = Column(Float, nullable=False)
    proteins = Column(Float, nullable=False)  # en grammes
    carbs = Column(Float, default=0)  # glucides
    fats = Column(Float, default=0)  # lipides
    created_at = Column(DateTime, default=datetime.utcnow)
    meal_type = Column(String, default="other")  # breakfast, lunch, dinner, snack
    
    def to_dict(self):
        return {
            "id": self.id,
            "image_path": self.image_path,
            "description": self.description,
            "calories": self.calories,
            "proteins": self.proteins,
            "carbs": self.carbs,
            "fats": self.fats,
            "created_at": self.created_at.isoformat(),
            "meal_type": self.meal_type
        }

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

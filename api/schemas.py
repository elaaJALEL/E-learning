from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class TuteurBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    specialite: str = Field(..., min_length=2, max_length=100)

class TuteurCreate(TuteurBase):
    pass

class TuteurResponse(TuteurBase):
    id_tuteur: str
    date_inscription: datetime
    
    class Config:
        from_attributes = True

class ApprenantBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    niveau: str = Field(..., pattern="^(Débutant|Intermédiaire|Avancé)$")

class CoursBase(BaseModel):
    titre: str = Field(..., min_length=5, max_length=200)
    categorie: str = Field(..., min_length=2, max_length=50)
    description: str = Field(..., min_length=10, max_length=1000)
    prix: float = Field(..., ge=0, le=1000)

class VideoBase(BaseModel):
    titre: str = Field(..., min_length=2, max_length=200)
    url: str = Field(..., pattern="^https?://")
    duree: int = Field(..., gt=0, le=360)  # max 6 heures
    ordre: int = Field(..., ge=1)

class ProgressionBase(BaseModel):
    progression: int = Field(..., ge=0, le=100)

class CacheStatsResponse(BaseModel):
    total_keys: int
    used_memory: str
    cache_hits: int
    cache_misses: int
    hit_rate: float
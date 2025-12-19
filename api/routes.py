from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import uuid

from services.cours_service import CoursService
from services.utilisateur_service import UtilisateurService

router = APIRouter()
cours_service = CoursService()
user_service = UtilisateurService()

# Modèles Pydantic pour la validation
class CoursCreate(BaseModel):
    titre: str
    categorie: str
    description: str
    id_tuteur: str
    prix: float = 0.0

class VideoCreate(BaseModel):
    titre: str
    url: str
    id_cours: str
    duree: int
    ordre: int

class ProgressionUpdate(BaseModel):
    apprenant_id: str
    cours_id: str
    progression: int

class TuteurCreate(BaseModel):
    nom: str
    email: str
    specialite: str

class ApprenantCreate(BaseModel):
    nom: str
    email: str
    niveau: str

# Routes Cours
@router.post("/cours", tags=["Cours"])
def creer_cours(cours: CoursCreate):
    try:
        cours_data = cours.dict()
        cours_data['id_tuteur'] = uuid.UUID(cours_data['id_tuteur'])
        return cours_service.creer_cours(cours_data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/cours/{cours_id}", tags=["Cours"])
def get_cours(cours_id: str):
    try:
        result = cours_service.get_cours_par_id(uuid.UUID(cours_id))
        if not result:
            raise HTTPException(status_code=404, detail="Cours non trouvé")
        return result
    except ValueError:
        raise HTTPException(status_code=400, detail="ID invalide")

@router.get("/tuteurs/{tuteur_id}/cours", tags=["Cours"])
def get_cours_par_tuteur(tuteur_id: str):
    try:
        return cours_service.get_cours_par_tuteur(uuid.UUID(tuteur_id))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Routes Vidéos
@router.post("/videos", tags=["Videos"])
def ajouter_video(video: VideoCreate):
    try:
        video_data = video.dict()
        video_data['id_cours'] = uuid.UUID(video_data['id_cours'])
        return cours_service.ajouter_video(video_data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Routes Progression
@router.put("/progression", tags=["Progression"])
def update_progression(progression: ProgressionUpdate):
    try:
        return cours_service.mettre_a_jour_progression(
            uuid.UUID(progression.apprenant_id),
            uuid.UUID(progression.cours_id),
            progression.progression
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/apprenants/{apprenant_id}/progression", tags=["Progression"])
def get_progression(apprenant_id: str):
    try:
        return cours_service.get_progression_apprenant(uuid.UUID(apprenant_id))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Routes Utilisateurs
@router.post("/tuteurs", tags=["Utilisateurs"])
def creer_tuteur(tuteur: TuteurCreate):
    try:
        return user_service.creer_tuteur(tuteur.dict())
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/apprenants", tags=["Utilisateurs"])
def creer_apprenant(apprenant: ApprenantCreate):
    try:
        return user_service.creer_apprenant(apprenant.dict())
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Routes Statistiques
@router.get("/statistiques", tags=["Statistiques"])
def get_statistiques():
    try:
        return user_service.get_statistiques()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Routes Cache
@router.get("/cache/cours-populaires", tags=["Cache"])
def get_cours_populaires():
    try:
        redis = user_service.redis
        return redis.get_popular_courses(10)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/cache/videos-recentes", tags=["Cache"])
def get_videos_recentes():
    try:
        redis = user_service.redis
        return redis.get_recent_videos(10)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
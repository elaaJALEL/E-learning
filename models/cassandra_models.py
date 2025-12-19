from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import uuid

@dataclass
class Tuteur:
    id_tuteur: uuid.UUID
    nom: str
    email: str
    specialite: str
    date_inscription: datetime = None
    
    def to_dict(self):
        return {
            'id_tuteur': str(self.id_tuteur),
            'nom': self.nom,
            'email': self.email,
            'specialite': self.specialite,
            'date_inscription': self.date_inscription.isoformat() if self.date_inscription else None
        }

@dataclass
class Apprenant:
    id_apprenant: uuid.UUID
    nom: str
    email: str
    niveau: str
    date_inscription: datetime = None
    
    def to_dict(self):
        return {
            'id_apprenant': str(self.id_apprenant),
            'nom': self.nom,
            'email': self.email,
            'niveau': self.niveau,
            'date_inscription': self.date_inscription.isoformat() if self.date_inscription else None
        }

@dataclass
class Cours:
    id_cours: uuid.UUID
    titre: str
    categorie: str
    description: str
    id_tuteur: uuid.UUID
    date_creation: datetime = None
    prix: float = 0.0
    
    def to_dict(self):
        return {
            'id_cours': str(self.id_cours),
            'titre': self.titre,
            'categorie': self.categorie,
            'description': self.description,
            'id_tuteur': str(self.id_tuteur),
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'prix': float(self.prix)
        }

@dataclass
class Video:
    id_video: uuid.UUID
    titre: str
    url: str
    id_cours: uuid.UUID
    duree: int
    ordre: int
    
    def to_dict(self):
        return {
            'id_video': str(self.id_video),
            'titre': self.titre,
            'url': self.url,
            'id_cours': str(self.id_cours),
            'duree': self.duree,
            'ordre': self.ordre
        }

@dataclass
class Progression:
    id_apprenant: uuid.UUID
    id_cours: uuid.UUID
    progression: int
    date_maj: datetime = None
    
    def to_dict(self):
        return {
            'id_apprenant': str(self.id_apprenant),
            'id_cours': str(self.id_cours),
            'progression': self.progression,
            'date_maj': self.date_maj.isoformat() if self.date_maj else None
        }
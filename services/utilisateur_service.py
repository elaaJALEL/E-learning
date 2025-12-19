from database.cassandra_client import CassandraClient
from database.redis_client import RedisClient
from models.cassandra_models import Tuteur, Apprenant
import uuid
from datetime import datetime

class UtilisateurService:
    def __init__(self):
        self.cassandra = CassandraClient()
        self.redis = RedisClient()
    
    def creer_tuteur(self, tuteur_data):
        """Crée un nouveau tuteur"""
        tuteur_id = self.cassandra.generate_uuid()
        tuteur = Tuteur(
            id_tuteur=tuteur_id,
            **tuteur_data,
            date_inscription=datetime.now()
        )
        
        query = """
        INSERT INTO tuteurs (id_tuteur, nom, email, specialite, date_inscription)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        params = (
            tuteur.id_tuteur, tuteur.nom, tuteur.email,
            tuteur.specialite, tuteur.date_inscription
        )
        
        self.cassandra.execute(query, params)
        
        # Créer une session pour le tuteur
        session_id = str(uuid.uuid4())
        self.redis.set_user_session(session_id, {
            'user_id': str(tuteur_id),
            'nom': tuteur.nom,
            'email': tuteur.email,
            'role': 'tuteur',
            'date_connexion': datetime.now().isoformat()
        })
        
        return {
            'tuteur': tuteur.to_dict(),
            'session_id': session_id
        }
    
    def creer_apprenant(self, apprenant_data):
        """Crée un nouvel apprenant"""
        apprenant_id = self.cassandra.generate_uuid()
        apprenant = Apprenant(
            id_apprenant=apprenant_id,
            **apprenant_data,
            date_inscription=datetime.now()
        )
        
        query = """
        INSERT INTO apprenants (id_apprenant, nom, email, niveau, date_inscription)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        params = (
            apprenant.id_apprenant, apprenant.nom, apprenant.email,
            apprenant.niveau, apprenant.date_inscription
        )
        
        self.cassandra.execute(query, params)
        
        # Créer une session pour l'apprenant
        session_id = str(uuid.uuid4())
        self.redis.set_user_session(session_id, {
            'user_id': str(apprenant_id),
            'nom': apprenant.nom,
            'email': apprenant.email,
            'role': 'apprenant',
            'date_connexion': datetime.now().isoformat()
        })
        
        return {
            'apprenant': apprenant.to_dict(),
            'session_id': session_id
        }
    
    def get_statistiques(self):
        """Récupère les statistiques depuis Redis"""
        return {
            'cours_populaires': self.redis.get_popular_courses(5),
            'videos_recentes': self.redis.get_recent_videos(10),
            'vues_totales': self.estimate_total_views()
        }
    
    def estimate_total_views(self):
        """Estime le nombre total de vues (exemple simplifié)"""
        # Cette méthode pourrait être améliorée
        keys = self.redis.client.keys("*:vues")
        total = 0
        for key in keys:
            total += int(self.redis.client.get(key) or 0)
        return total
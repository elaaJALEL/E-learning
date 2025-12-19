from database.cassandra_client import CassandraClient
from database.redis_client import RedisClient
from models.cassandra_models import Cours, Video, Progression
import uuid
from datetime import datetime

class CoursService:
    def __init__(self):
        self.cassandra = CassandraClient()
        self.redis = RedisClient()
    
    def creer_cours(self, cours_data):
        """Crée un nouveau cours"""
        cours_id = self.cassandra.generate_uuid()
        cours = Cours(
            id_cours=cours_id,
            **cours_data,
            date_creation=datetime.now()
        )
        
        query = """
        INSERT INTO cours (id_cours, titre, categorie, description, 
                          id_tuteur, date_creation, prix)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        
        params = (
            cours.id_cours, cours.titre, cours.categorie, cours.description,
            cours.id_tuteur, cours.date_creation, cours.prix
        )
        
        self.cassandra.execute(query, params)
        
        # Invalider le cache des cours
        self.redis.delete_cache("cours:liste")
        
        return cours.to_dict()
    
    def get_cours_par_id(self, cours_id, use_cache=True):
        """Récupère un cours par son ID avec cache"""
        cache_key = f"cours:{cours_id}"
        
        # Essayer d'abord le cache
        if use_cache:
            cached = self.redis.get_cache(cache_key)
            if cached:
                print(f"✅ Cours {cours_id} récupéré depuis Redis")
                return cached
        
        # Si pas en cache, chercher dans Cassandra
        query = "SELECT * FROM cours WHERE id_cours = %s"
        result = self.cassandra.execute(query, (cours_id,)).one()
        
        if result:
            # Mettre en cache
            self.redis.set_cache(cache_key, result)
            # Incrémenter la popularité
            self.redis.increment_course_popularity(cours_id)
            
            return result
        
        return None
    
    def get_cours_par_tuteur(self, tuteur_id):
        """Récupère tous les cours d'un tuteur"""
        query = """
        SELECT * FROM cours 
        WHERE id_tuteur = %s 
        ALLOW FILTERING
        """
        
        results = self.cassandra.execute(query, (tuteur_id,))
        return [dict(row) for row in results]
    
    def ajouter_video(self, video_data):
        """Ajoute une vidéo à un cours"""
        video_id = self.cassandra.generate_uuid()
        video = Video(id_video=video_id, **video_data)
        
        query = """
        INSERT INTO videos (id_video, titre, url, id_cours, duree, ordre)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        
        params = (
            video.id_video, video.titre, video.url,
            video.id_cours, video.duree, video.ordre
        )
        
        self.cassandra.execute(query, params)
        
        # Ajouter à la liste des vidéos récentes
        self.redis.add_recent_video(video_id)
        # Incrémenter les vues
        self.redis.increment_view_count("video", video_id)
        # Invalider le cache du cours
        self.redis.delete_cache(f"cours:{video.id_cours}")
        
        return video.to_dict()
    
    def mettre_a_jour_progression(self, apprenant_id, cours_id, progression):
        """Met à jour la progression d'un apprenant"""
        query = """
        INSERT INTO progression (id_apprenant, id_cours, progression, date_maj)
        VALUES (%s, %s, %s, %s)
        """
        
        params = (
            apprenant_id, cours_id, progression, datetime.now()
        )
        
        self.cassandra.execute(query, params)
        
        # Mettre en cache la progression
        cache_key = f"progression:{apprenant_id}:{cours_id}"
        self.redis.set_cache(cache_key, {
            'apprenant_id': str(apprenant_id),
            'cours_id': str(cours_id),
            'progression': progression,
            'date_maj': datetime.now().isoformat()
        })
        
        return {'message': 'Progression mise à jour'}
    
    def get_progression_apprenant(self, apprenant_id):
        """Récupère la progression d'un apprenant"""
        query = """
        SELECT * FROM progression 
        WHERE id_apprenant = %s
        """
        
        results = self.cassandra.execute(query, (apprenant_id,))
        return [dict(row) for row in results]
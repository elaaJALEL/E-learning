"""
Client Redis pour le projet E-LearnX
Conforme aux spécifications du mini-projet:
- Cache des cours populaires (Sorted Set)
- Gestion des sessions utilisateurs (Hash)
- Liste des vidéos récentes (List)
- Compteur de vues (String/Counter)
"""

import redis
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class RedisClient:
    def __init__(self, host='localhost', port=6379, db=0, password=None):
        """
        Initialise le client Redis
        :param host: Hôte Redis
        :param port: Port Redis
        :param db: Base de données Redis
        :param password: Mot de passe Redis (optionnel)
        """
        self.host = host
        self.port = port
        self.db = db
        self.password = password
        self.client = None
    
    def connect(self):
        """Établir la connexion à Redis"""
        try:
            self.client = redis.Redis(
                host=self.host,
                port=self.port,
                db=self.db,
                password=self.password,
                decode_responses=True,  # Retourne des strings au lieu de bytes
                socket_connect_timeout=3,
                socket_timeout=3
            )
            
            # Test de connexion
            if self.client.ping():
                logger.info(f"✅ Connecté à Redis sur {self.host}:{self.port}")
                return True
            else:
                logger.error("❌ Redis ne répond pas au ping")
                return False
                
        except redis.exceptions.AuthenticationError:
            logger.error("❌ Erreur d'authentification Redis")
            # Mode démo
            self._create_mock_client()
            return False
        except redis.exceptions.ConnectionError:
            logger.error("❌ Impossible de se connecter à Redis")
            # Mode démo
            self._create_mock_client()
            return False
        except Exception as e:
            logger.error(f"❌ Erreur Redis inattendue: {e}")
            self._create_mock_client()
            return False
    
    def _create_mock_client(self):
        """Créer un client mock pour le mode démo"""
        class MockClient:
            def __init__(self):
                self.cache = {}
                self.counters = {}
                self.lists = {}
                self.sorted_sets = {}
            
            def ping(self):
                return True
            
            def incr(self, key):
                self.counters[key] = self.counters.get(key, 0) + 1
                return self.counters[key]
            
            def lpush(self, key, value):
                if key not in self.lists:
                    self.lists[key] = []
                self.lists[key].insert(0, value)
                return len(self.lists[key])
            
            def lrange(self, key, start, end):
                if key in self.lists:
                    return self.lists[key][start:end]
                return []
            
            def ltrim(self, key, start, end):
                if key in self.lists:
                    self.lists[key] = self.lists[key][start:end+1]
                    return True
                return False
            
            def setex(self, key, time, value):
                self.cache[key] = {
                    'value': value,
                    'expire': time
                }
                return True
            
            def get(self, key):
                if key in self.cache:
                    return self.cache[key]['value']
                return None
            
            def zadd(self, key, mapping):
                if key not in self.sorted_sets:
                    self.sorted_sets[key] = {}
                for member, score in mapping.items():
                    self.sorted_sets[key][member] = score
                return True
            
            def zincrby(self, key, increment, member):
                if key not in self.sorted_sets:
                    self.sorted_sets[key] = {}
                self.sorted_sets[key][member] = self.sorted_sets[key].get(member, 0) + increment
                return self.sorted_sets[key][member]
            
            def zrevrange(self, key, start, end, withscores=False):
                if key not in self.sorted_sets:
                    return []
                
                sorted_items = sorted(self.sorted_sets[key].items(), 
                                     key=lambda x: x[1], reverse=True)
                
                if withscores:
                    return sorted_items[start:end+1]
                else:
                    return [item[0] for item in sorted_items[start:end+1]]
            
            def delete(self, *keys):
                deleted = 0
                for key in keys:
                    if key in self.cache:
                        del self.cache[key]
                        deleted += 1
                return deleted
        
        self.client = MockClient()
        logger.info("⚠️  Mode démo Redis activé")
    
    # ===== MÉTHODES SPÉCIFIÉES DANS LE PROJET =====
    
    def incrementer_vues(self, cours_id):
        """
        INCR cours:123:vues
        Spécification: "Compteur de vues (String/Counter)"
        """
        try:
            key = f"cours:{cours_id}:vues"
            return self.client.incr(key)
        except Exception as e:
            logger.error(f"Erreur incrementer_vues: {e}")
            return 0
    
    def ajouter_video_recente(self, video_id):
        """
        LPUSH videos_recents video_789
        Spécification: "Liste des vidéos récentes (List)"
        """
        try:
            self.client.lpush("videos_recents", video_id)
            # Garder seulement les 10 dernières vidéos
            self.client.ltrim("videos_recents", 0, 9)
            return True
        except Exception as e:
            logger.error(f"Erreur ajouter_video_recente: {e}")
            return False
    
    def get_videos_recentes(self, limit=10):
        """Récupérer les vidéos récentes"""
        try:
            return self.client.lrange("videos_recents", 0, limit-1)
        except Exception as e:
            logger.error(f"Erreur get_videos_recentes: {e}")
            return []
    
    def set_session_utilisateur(self, session_id, user_data, expire=3600):
        """
        SETEX session:user_15 3600 {nom:'Ali', role:'apprenant'}
        Spécification: "Gestion des sessions utilisateurs (Hash)"
        """
        try:
            key = f"session:{session_id}"
            self.client.setex(key, expire, json.dumps(user_data))
            return True
        except Exception as e:
            logger.error(f"Erreur set_session_utilisateur: {e}")
            return False
    
    def get_session_utilisateur(self, session_id):
        """Récupérer une session utilisateur"""
        try:
            key = f"session:{session_id}"
            data = self.client.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            logger.error(f"Erreur get_session_utilisateur: {e}")
            return None
    
    def ajouter_cours_populaire(self, cours_id, score=1):
        """
        ZADD cours_populaires 1 cours_123
        Spécification: "Cache des cours populaires (Sorted Set)"
        """
        try:
            self.client.zadd("cours_populaires", {cours_id: score})
            return True
        except Exception as e:
            logger.error(f"Erreur ajouter_cours_populaire: {e}")
            return False
    
    def incrementer_popularite(self, cours_id, increment=1):
        """Incrémenter la popularité d'un cours"""
        try:
            return self.client.zincrby("cours_populaires", increment, cours_id)
        except Exception as e:
            logger.error(f"Erreur incrementer_popularite: {e}")
            return 0
    
    def get_cours_populaires(self, limit=10):
        """Récupérer les cours populaires"""
        try:
            return self.client.zrevrange("cours_populaires", 0, limit-1, withscores=True)
        except Exception as e:
            logger.error(f"Erreur get_cours_populaires: {e}")
            return []
    
    # ===== MÉTHODES SUPPLEMENTAIRES =====
    
    def mettre_en_cache(self, key, data, expire=300):
        """Mettre des données en cache"""
        try:
            self.client.setex(key, expire, json.dumps(data))
            return True
        except Exception as e:
            logger.error(f"Erreur mettre_en_cache: {e}")
            return False
    
    def get_cache(self, key):
        """Récupérer des données du cache"""
        try:
            data = self.client.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            logger.error(f"Erreur get_cache: {e}")
            return None
    
    def delete_cache(self, key):
        """Supprimer du cache"""
        try:
            return self.client.delete(key)
        except Exception as e:
            logger.error(f"Erreur delete_cache: {e}")
            return 0
from database.redis_client import RedisClient
from datetime import datetime, timedelta
import json

class CacheService:
    def __init__(self):
        self.redis = RedisClient()
    
    def cache_course_with_videos(self, course_id, course_data, videos_data):
        """Cache un cours avec ses vidéos"""
        cache_key = f"cours_complet:{course_id}"
        data = {
            'cours': course_data,
            'videos': videos_data,
            'cached_at': datetime.now().isoformat(),
            'ttl': 3600
        }
        self.redis.set_cache(cache_key, data, ttl=3600)
        return True
    
    def get_cached_course_with_videos(self, course_id):
        """Récupère un cours avec ses vidéos depuis le cache"""
        cache_key = f"cours_complet:{course_id}"
        return self.redis.get_cache(cache_key)
    
    def cache_user_activity(self, user_id, activity_type, details):
        """Cache l'activité d'un utilisateur"""
        key = f"activite:{user_id}:{datetime.now().strftime('%Y%m%d')}"
        activity = {
            'type': activity_type,
            'details': details,
            'timestamp': datetime.now().isoformat()
        }
        self.redis.client.lpush(key, json.dumps(activity))
        self.redis.client.ltrim(key, 0, 99)  # Garde les 100 dernières activités
        self.redis.client.expire(key, 86400)  # Expire après 24h
    
    def get_user_today_activities(self, user_id):
        """Récupère les activités du jour d'un utilisateur"""
        key = f"activite:{user_id}:{datetime.now().strftime('%Y%m%d')}"
        activities = self.redis.client.lrange(key, 0, -1)
        return [json.loads(a) for a in activities]
    
    def cache_search_results(self, query, results):
        """Cache les résultats de recherche"""
        cache_key = f"recherche:{query.lower().replace(' ', '_')}"
        self.redis.set_cache(cache_key, results, ttl=1800)  # 30 minutes
    
    def get_cached_search_results(self, query):
        """Récupère les résultats de recherche depuis le cache"""
        cache_key = f"recherche:{query.lower().replace(' ', '_')}"
        return self.redis.get_cache(cache_key)
    
    def invalidate_course_cache(self, course_id):
        """Invalide tous les caches liés à un cours"""
        patterns = [
            f"cours:{course_id}",
            f"cours_complet:{course_id}",
            "cours:liste",
            "cours:populaires:*"
        ]
        
        for pattern in patterns:
            keys = self.redis.client.keys(pattern)
            if keys:
                self.redis.client.delete(*keys)
    
    def get_cache_stats(self):
        """Récupère les statistiques du cache"""
        info = self.redis.client.info('memory')
        keys_count = len(self.redis.client.keys('*'))
        
        return {
            'total_keys': keys_count,
            'used_memory': info.get('used_memory_human', 'N/A'),
            'cache_hits': info.get('keyspace_hits', 0),
            'cache_misses': info.get('keyspace_misses', 0),
            'hit_rate': self.calculate_hit_rate(info)
        }
    
    def calculate_hit_rate(self, info):
        """Calcule le taux de réussite du cache"""
        hits = info.get('keyspace_hits', 0)
        misses = info.get('keyspace_misses', 0)
        total = hits + misses
        return (hits / total * 100) if total > 0 else 0
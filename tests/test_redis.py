import pytest
import json

from database.redis_client import RedisClient

class TestRedis:
    @pytest.fixture
    def redis_client(self):
        client = RedisClient()
        # Nettoyer Redis avant le test
        client.client.flushdb()
        yield client
        # Nettoyer après le test
        client.client.flushdb()
    
    def test_connection(self, redis_client):
        """Test de connexion à Redis"""
        assert redis_client.client.ping() == True
    
    def test_cache_set_get(self, redis_client):
        """Test de mise en cache et récupération"""
        test_data = {'id': 1, 'name': 'Test', 'value': 42}
        
        # Mettre en cache
        result = redis_client.set_cache('test:key', test_data, ttl=60)
        assert result == True
        
        # Récupérer du cache
        cached = redis_client.get_cache('test:key')
        assert cached == test_data
    
    def test_popular_courses(self, redis_client):
        """Test du système de cours populaires"""
        # Ajouter des cours populaires
        for i in range(1, 6):
            redis_client.increment_course_popularity(f'course_{i}')
        
        # Ajouter plus de vues au cours 3
        redis_client.increment_course_popularity('course_3')
        redis_client.increment_course_popularity('course_3')
        
        # Récupérer les cours populaires
        popular = redis_client.get_popular_courses(3)
        
        # Vérifier que course_3 est le plus populaire
        assert len(popular) == 3
        assert popular[0][0] == 'cours:course_3'
    
    def test_recent_videos(self, redis_client):
        """Test de la liste des vidéos récentes"""
        # Ajouter des vidéos
        for i in range(1, 6):
            redis_client.add_recent_video(f'video_{i}')
        
        # Récupérer les vidéos récentes
        recent = redis_client.get_recent_videos(3)
        
        # Vérifier l'ordre (le dernier ajouté en premier)
        assert len(recent) == 3
        assert recent[0] == 'video:video_5'
        assert recent[1] == 'video:video_4'
        assert recent[2] == 'video:video_3'
    
    def test_view_counter(self, redis_client):
        """Test du compteur de vues"""
        # Incrémenter les vues
        redis_client.increment_view_count('cours', '123')
        redis_client.increment_view_count('cours', '123')
        redis_client.increment_view_count('video', '456')
        
        # Vérifier les compteurs
        assert redis_client.get_view_count('cours', '123') == 2
        assert redis_client.get_view_count('video', '456') == 1
        assert redis_client.get_view_count('cours', '999') == 0  # Non existant
import pytest
import uuid
from datetime import datetime

from database.cassandra_client import CassandraClient
from services.cours_service import CoursService

class TestCassandra:
    @pytest.fixture
    def cassandra_client(self):
        client = CassandraClient()
        yield client
        # Nettoyage après les tests
        client.execute("TRUNCATE elearnx.cours")
        client.execute("TRUNCATE elearnx.tuteurs")
    
    def test_connection(self, cassandra_client):
        """Test de connexion à Cassandra"""
        result = cassandra_client.execute("SELECT keyspace_name FROM system_schema.keyspaces")
        keyspaces = [row['keyspace_name'] for row in result]
        assert 'elearnx' in keyspaces
    
    def test_create_course(self, cassandra_client):
        """Test de création d'un cours"""
        cours_service = CoursService()
        
        # Créer un tuteur de test
        tuteur_id = uuid.uuid4()
        query = """
        INSERT INTO tuteurs (id_tuteur, nom, email, specialite, date_inscription)
        VALUES (%s, %s, %s, %s, %s)
        """
        cassandra_client.execute(query, (
            tuteur_id,
            "Test Tuteur",
            "test@example.com",
            "Informatique",
            datetime.now()
        ))
        
        # Créer un cours
        cours_data = {
            'titre': 'Cours de Test',
            'categorie': 'Test',
            'description': 'Description test',
            'id_tuteur': tuteur_id,
            'prix': 0.0
        }
        
        result = cours_service.creer_cours(cours_data)
        assert result['titre'] == 'Cours de Test'
        assert 'id_cours' in result
    
    def test_get_courses_by_tutor(self, cassandra_client):
        """Test de récupération des cours par tuteur"""
        cours_service = CoursService()
        
        # Créer un tuteur
        tuteur_id = uuid.uuid4()
        query = """
        INSERT INTO tuteurs (id_tuteur, nom, email, specialite, date_inscription)
        VALUES (%s, %s, %s, %s, %s)
        """
        cassandra_client.execute(query, (
            tuteur_id,
            "Tuteur Test",
            "tuteur@test.com",
            "Math",
            datetime.now()
        ))
        
        # Ajouter plusieurs cours
        for i in range(3):
            cours_id = uuid.uuid4()
            query = """
            INSERT INTO cours (id_cours, titre, categorie, description, id_tuteur, date_creation, prix)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cassandra_client.execute(query, (
                cours_id,
                f"Cours Test {i}",
                "Math",
                f"Description {i}",
                tuteur_id,
                datetime.now(),
                0.0
            ))
        
        # Récupérer les cours du tuteur
        courses = cours_service.get_cours_par_tuteur(tuteur_id)
        assert len(courses) == 3
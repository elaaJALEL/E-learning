"""
Client Cassandra pour le projet E-LearnX
Conforme aux spécifications du mini-projet:
- Tables: cours, tuteurs, apprenants, videos, progression
- Requêtes: cours par tuteur, progression apprenant, mise à jour progression
"""

from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider
from cassandra.query import dict_factory
import uuid
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class CassandraClient:
    def __init__(self, hosts=['localhost'], port=9042, keyspace='elearnx'):
        """
        Initialise le client Cassandra
        :param hosts: Liste des hôtes Cassandra
        :param port: Port Cassandra
        :param keyspace: Keyspace à utiliser
        """
        self.hosts = hosts
        self.port = port
        self.keyspace = keyspace
        self.cluster = None
        self.session = None
        
    def connect(self):
        """Établir la connexion à Cassandra et créer le schéma"""
        try:
            # Connexion au cluster
            self.cluster = Cluster(
                self.hosts,
                port=self.port,
                connect_timeout=10
            )
            self.session = self.cluster.connect()
            self.session.row_factory = dict_factory
            
            logger.info(f"✅ Connecté à Cassandra sur {self.hosts}:{self.port}")
            
            # Créer le schéma selon les spécifications du projet
            self._create_schema()
            
            # Insérer des données de démonstration
            self._insert_demo_data()
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur connexion Cassandra: {e}")
            # Mode démo - créer une session mock
            self._create_mock_session()
            return False
    
    def _create_mock_session(self):
        """Créer une session mock pour le mode démo"""
        class MockSession:
            def execute(self, query, params=None):
                logger.info(f"[DÉMO Cassandra] Query: {query}")
                logger.info(f"[DÉMO Cassandra] Params: {params}")
                return []
        
        self.session = MockSession()
        logger.info("⚠️  Mode démo Cassandra activé")
    
    def _create_schema(self):
        """Créer le schéma Cassandra selon les spécifications du projet"""
        
        # Création du keyspace
        self.session.execute(f"""
            CREATE KEYSPACE IF NOT EXISTS {self.keyspace}
            WITH replication = {{'class': 'SimpleStrategy', 'replication_factor': 1}}
        """)
        
        self.session.set_keyspace(self.keyspace)
        
        # ===== TABLES SPÉCIFIÉES DANS LE PROJET =====
        
        # Table cours (spécifiée dans le projet)
        self.session.execute("""
            CREATE TABLE IF NOT EXISTS cours (
                id_cours UUID PRIMARY KEY,
                titre TEXT,
                categorie TEXT,
                description TEXT,
                id_tuteur UUID,
                prix DECIMAL,
                duree TEXT,
                date_creation TIMESTAMP,
                niveau TEXT
            )
        """)
        
        # Table tuteurs (spécifiée dans le projet)
        self.session.execute("""
            CREATE TABLE IF NOT EXISTS tuteurs (
                id_tuteur UUID PRIMARY KEY,
                nom TEXT,
                email TEXT,
                specialite TEXT,
                date_inscription TIMESTAMP
            )
        """)
        
        # Table apprenants (spécifiée dans le projet)
        self.session.execute("""
            CREATE TABLE IF NOT EXISTS apprenants (
                id_apprenant UUID PRIMARY KEY,
                nom TEXT,
                email TEXT,
                niveau TEXT,
                date_inscription TIMESTAMP
            )
        """)
        
        # Table videos (spécifiée dans le projet)
        self.session.execute("""
            CREATE TABLE IF NOT EXISTS videos (
                id_video UUID PRIMARY KEY,
                titre TEXT,
                url TEXT,
                id_cours UUID,
                duree INT,
                ordre INT,
                date_ajout TIMESTAMP
            )
        """)
        
        # Table progression (spécifiée dans le projet)
        self.session.execute("""
            CREATE TABLE IF NOT EXISTS progression (
                id_apprenant UUID,
                id_cours UUID,
                progression INT,
                date_maj TIMESTAMP,
                PRIMARY KEY (id_apprenant, id_cours)
            )
        """)
        
        # Index pour optimiser les recherches
        self.session.execute("""
            CREATE INDEX IF NOT EXISTS idx_cours_tuteur 
            ON cours(id_tuteur)
        """)
        
        self.session.execute("""
            CREATE INDEX IF NOT EXISTS idx_cours_categorie 
            ON cours(categorie)
        """)
        
        self.session.execute("""
            CREATE INDEX IF NOT EXISTS idx_videos_cours 
            ON videos(id_cours)
        """)
        
        logger.info("✅ Schéma Cassandra créé avec succès")
    
    def _insert_demo_data(self):
        """Insérer des données de démonstration"""
        try:
            # Tuteurs de démo
            tuteurs = [
                {
                    'id': uuid.uuid4(),
                    'nom': 'Jean Dupont',
                    'email': 'jean@elearnx.com',
                    'specialite': 'Bases de données NoSQL'
                },
                {
                    'id': uuid.uuid4(),
                    'nom': 'Marie Curie',
                    'email': 'marie@elearnx.com',
                    'specialite': 'Data Science'
                }
            ]
            
            for tuteur in tuteurs:
                self.session.execute("""
                    INSERT INTO tuteurs (id_tuteur, nom, email, specialite, date_inscription)
                    VALUES (%s, %s, %s, %s, toTimestamp(now()))
                """, (tuteur['id'], tuteur['nom'], tuteur['email'], tuteur['specialite']))
            
            # Cours de démo
            cours_data = [
                {
                    'id': uuid.uuid4(),
                    'titre': 'Introduction à Cassandra',
                    'categorie': 'Bases de données NoSQL',
                    'description': 'Apprenez les fondamentaux de Cassandra',
                    'tuteur_id': tuteurs[0]['id'],
                    'prix': 49.99,
                    'duree': '8 heures',
                    'niveau': 'Débutant'
                },
                {
                    'id': uuid.uuid4(),
                    'titre': 'Redis Avancé',
                    'categorie': 'Bases de données NoSQL',
                    'description': 'Maîtrisez Redis pour le caching',
                    'tuteur_id': tuteurs[0]['id'],
                    'prix': 39.99,
                    'duree': '6 heures',
                    'niveau': 'Intermédiaire'
                }
            ]
            
            for cours in cours_data:
                self.session.execute("""
                    INSERT INTO cours (id_cours, titre, categorie, description, 
                                     id_tuteur, prix, duree, date_creation, niveau)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, toTimestamp(now()), %s)
                """, (cours['id'], cours['titre'], cours['categorie'], cours['description'],
                     cours['tuteur_id'], cours['prix'], cours['duree'], cours['niveau']))
            
            logger.info("✅ Données de démo insérées dans Cassandra")
            
        except Exception as e:
            logger.warning(f"⚠️ Impossible d'insérer données démo: {e}")
    
    # ===== MÉTHODES SPÉCIFIÉES DANS LE PROJET =====
    
    def get_cours_par_tuteur(self, tuteur_id):
        """
        1. Afficher tous les cours d'un tuteur
        Spécification du projet: "Afficher tous les cours d'un tuteur"
        """
        try:
            query = """
                SELECT id_cours, titre, categorie, description, prix, duree, niveau
                FROM cours 
                WHERE id_tuteur = %s
                ALLOW FILTERING
            """
            result = self.session.execute(query, (uuid.UUID(tuteur_id),))
            return list(result)
        except Exception as e:
            logger.error(f"Erreur get_cours_par_tuteur: {e}")
            return []
    
    def get_progression_apprenant(self, apprenant_id, cours_id=None):
        """
        2. Afficher la progression d'un apprenant
        Spécification du projet: "Afficher la progression d'un apprenant"
        """
        try:
            if cours_id:
                query = """
                    SELECT id_apprenant, id_cours, progression, date_maj
                    FROM progression 
                    WHERE id_apprenant = %s AND id_cours = %s
                """
                result = self.session.execute(query, (uuid.UUID(apprenant_id), uuid.UUID(cours_id)))
            else:
                query = """
                    SELECT id_apprenant, id_cours, progression, date_maj
                    FROM progression 
                    WHERE id_apprenant = %s
                """
                result = self.session.execute(query, (uuid.UUID(apprenant_id),))
            
            return list(result)
        except Exception as e:
            logger.error(f"Erreur get_progression_apprenant: {e}")
            return []
    
    def update_progression(self, apprenant_id, cours_id, progression):
        """
        3. Mettre à jour la progression
        Spécification du projet: "Mettre à jour la progression"
        """
        try:
            query = """
                INSERT INTO progression (id_apprenant, id_cours, progression, date_maj)
                VALUES (%s, %s, %s, toTimestamp(now()))
            """
            self.session.execute(query, (uuid.UUID(apprenant_id), uuid.UUID(cours_id), progression))
            return True
        except Exception as e:
            logger.error(f"Erreur update_progression: {e}")
            return False
    
    # ===== MÉTHODES SUPPLEMENTAIRES =====
    
    def get_all_cours(self, limit=50):
        """Récupérer tous les cours"""
        try:
            query = f"""
                SELECT id_cours, titre, categorie, description, prix, duree, niveau
                FROM cours 
                LIMIT {limit}
            """
            result = self.session.execute(query)
            return list(result)
        except Exception as e:
            logger.error(f"Erreur get_all_cours: {e}")
            return []
    
    def get_cours_by_id(self, cours_id):
        """Récupérer un cours par son ID"""
        try:
            query = """
                SELECT id_cours, titre, categorie, description, prix, duree, niveau
                FROM cours 
                WHERE id_cours = %s
            """
            result = self.session.execute(query, (uuid.UUID(cours_id),))
            return list(result)
        except Exception as e:
            logger.error(f"Erreur get_cours_by_id: {e}")
            return []
    
    def close(self):
        """Fermer la connexion"""
        if self.cluster:
            self.cluster.shutdown()
            logger.info("✅ Connexion Cassandra fermée")
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Cassandra
    CASSANDRA_HOSTS = ['localhost']
    CASSANDRA_PORT = 9042
    CASSANDRA_KEYSPACE = 'elearnx'
    
    # Redis
    REDIS_HOST = 'localhost'
    REDIS_PORT = 6379
    REDIS_DB = 0
    REDIS_PASSWORD = os.getenv("REDIS_PASSWORD") 

    # Cache settings
    CACHE_TTL = 3600  # 1 heure
    SESSION_TTL = 1800  # 30 minutes
    
    # Application
    APP_TITLE = "E-LearnX Platform"
    APP_VERSION = "1.0.0"

config = Config()
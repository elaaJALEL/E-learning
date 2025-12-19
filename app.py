from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import uvicorn
from pathlib import Path
import logging
import traceback
from typing import Optional
from fastapi import FastAPI, Request, Form, Depends, HTTPException 
from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import uvicorn
from pathlib import Path
import logging
import traceback
from typing import Optional
import uuid
from datetime import datetime
import json
import time 



# ===== CONFIGURATION LOGGING =====
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== APPLICATION FASTAPI =====
app = FastAPI(
    title="E-LearnX Platform", 
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# ===== CONFIGURATION DOSSIERS =====
BASE_DIR = Path(__file__).parent

# Créer les dossiers s'ils n'existent pas
static_dir = BASE_DIR / "frontend" / "static"
templates_dir = BASE_DIR / "frontend" / "templates"

static_dir.mkdir(parents=True, exist_ok=True)
templates_dir.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
templates = Jinja2Templates(directory=str(templates_dir))

# ===== SÉCURITÉ SIMPLE =====
security = HTTPBasic()

# ===== IMPORT DES SERVICES (OPTIONNEL) =====
services_loaded = False
cassandra = None
redis = None

try:
    from database.cassandra_client import CassandraClient
    from database.redis_client import RedisClient
    
    # CORRECTION: Initialiser avec les bons paramètres
    cassandra = CassandraClient(hosts=['localhost'], port=9042, keyspace='elearnx')
    redis = RedisClient(host='localhost', port=6379, db=0, password='elearnx123')
    
    # CORRECTION: Appeler connect() explicitement
    cassandra_connected = cassandra.connect()
    redis_connected = redis.connect()
    
    services_loaded = cassandra_connected and redis_connected
    
    if services_loaded:
        logger.info("✅ Services Cassandra et Redis chargés avec succès")
    else:
        logger.warning("⚠️  Mode démo activé pour certains services")
        
except ImportError as e:
    logger.warning(f"⚠️ Modules database non trouvés: {e}")
    services_loaded = False
except Exception as e:
    logger.warning(f"⚠️ Erreur chargement services: {e}")
    services_loaded = False

# ===== DONNÉES DE DÉMO =====
def get_demo_cours():
    return [
        {
            "id_cours": "1",
            "titre": "Introduction à Cassandra",
            "categorie": "Bases de données NoSQL",
            "description": "Apprenez les fondamentaux de Cassandra NoSQL. Cours complet pour débutants avec exercices pratiques.",
            "prix": 49.99,
            "duree": "8 heures",
            "instructeur": "Jane Smith",
            "rating": 4.8,
            "etudiants": 150,
            "image": "cassandra"
        },
        {
            "id_cours": "2",
            "titre": "FastAPI Avancé - APIs Modernes",
            "categorie": "Développement Web", 
            "description": "Créez des APIs modernes avec FastAPI et Python. Performance, simplicité et documentation automatique.",
            "prix": 59.99,
            "duree": "10 heures",
            "instructeur": "John Doe",
            "rating": 4.9,
            "etudiants": 120,
            "image": "fastapi"
        },
        {
            "id_cours": "3", 
            "titre": "Redis pour Débutants",
            "categorie": "Bases de données NoSQL",
            "description": "Maîtrisez Redis pour le caching et les données en mémoire. Performances ultra-rapides garanties.",
            "prix": 39.99,
            "duree": "6 heures",
            "instructeur": "Alice Johnson",
            "rating": 4.7,
            "etudiants": 95,
            "image": "redis"
        }
    ]

def get_demo_stats():
    return {
        "total_cours": 12,
        "total_etudiants": 1250,
        "total_revenus": 45230.50,
        "cours_populaires": [
            {"nom": "Cassandra Fondamentaux", "inscrits": 245},
            {"nom": "FastAPI Avancé", "inscrits": 189},
            {"nom": "Redis Performance", "inscrits": 156}
        ]
    }

# ===== MIDDLEWARE POUR GESTION DES ERREURS =====
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return templates.TemplateResponse("404.html" if (templates_dir / "404.html").exists() else "error.html", {
        "request": request,
        "error": "Page non trouvée"
    }, status_code=404)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"❌ ERREUR: {exc}")
    logger.error(traceback.format_exc())
    
    if "text/html" in request.headers.get("accept", ""):
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error": str(exc)
        }, status_code=500)
    else:
        return JSONResponse(
            status_code=500,
            content={"message": "Internal Server Error", "error": str(exc)}
        )

# ===== PAGES PUBLIQUES =====

@app.get("/", response_class=HTMLResponse)
async def home_page(request: Request):
    """Page d'accueil principale"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "title": "E-LearnX - Plateforme E-Learning",
        "services_loaded": services_loaded
    })

@app.get("/cours", response_class=RedirectResponse)
async def redirect_cours():
    """Redirection vers la liste des cours"""
    return RedirectResponse(url="/cours/list")

@app.get("/cours/list", response_class=HTMLResponse)
async def cours_list_page(request: Request, categorie: Optional[str] = None, recherche: Optional[str] = None):
    """Page de liste des cours"""
    cours_data = get_demo_cours()
    
    # Filtrage simple
    if categorie:
        cours_data = [c for c in cours_data if categorie.lower() in c["categorie"].lower()]
    if recherche:
        cours_data = [c for c in cours_data if recherche.lower() in c["titre"].lower() or recherche.lower() in c["description"].lower()]
    
    return templates.TemplateResponse("cours/list.html", {
        "request": request,
        "cours": cours_data,
        "categories": ["Bases de données NoSQL", "Développement Web", "Data Science", "DevOps"],
        "categorie_selected": categorie,
        "recherche": recherche,
        "title": "Catalogue des Cours - E-LearnX"
    })

@app.get("/cours/{cours_id}", response_class=HTMLResponse)
async def cours_detail_page(request: Request, cours_id: str):
    """Page de détail d'un cours"""
    cours_data = get_demo_cours()
    cours = next((c for c in cours_data if c["id_cours"] == cours_id), None)
    
    if not cours:
        return RedirectResponse(url="/cours/list")
    
    return templates.TemplateResponse("cours/detail.html", {
        "request": request,
        "cours": cours,
        "title": f"{cours['titre']} - E-LearnX"
    })

@app.get("/cours/create", response_class=HTMLResponse)
async def create_course_page(request: Request):
    """Page de création de cours (pour tuteurs)"""
    return templates.TemplateResponse("cours/create.html", {
        "request": request,
        "title": "Créer un Cours - E-LearnX",
        "categories": ["Bases de données", "Développement Web", "Data Science", "DevOps", "Mobile", "UI/UX"]
    })

# ===== PAGES UTILISATEURS =====

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Page de connexion"""
    return templates.TemplateResponse("utilisateurs/login.html", {
        "request": request,
        "title": "Connexion - E-LearnX"
    })

@app.post("/login")
async def login_submit(request: Request):
    """Traitement du formulaire de connexion"""
    form_data = await request.form()
    # Ici normalement on vérifierait les identifiants
    return RedirectResponse(url="/dashboard/apprenant", status_code=303)

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    """Page d'inscription générale"""
    return templates.TemplateResponse("utilisateurs/register.html", {
        "request": request,
        "title": "Inscription - E-LearnX",
        "roles": ["apprenant", "tuteur", "administrateur"]
    })

@app.get("/inscription/apprenant", response_class=HTMLResponse)
async def inscription_apprenant_page(request: Request):
    """Page d'inscription pour apprenant"""
    return templates.TemplateResponse("utilisateurs/register.html", {
        "request": request,
        "title": "Inscription Apprenant - E-LearnX",
        "role_preselection": "apprenant",
        "roles": ["apprenant", "tuteur"]
    })

@app.get("/inscription/tuteur", response_class=HTMLResponse)
async def inscription_tuteur_page(request: Request):
    """Page d'inscription pour tuteur"""
    return templates.TemplateResponse("utilisateurs/register.html", {
        "request": request,
        "title": "Inscription Tuteur - E-LearnX",
        "role_preselection": "tuteur",
        "roles": ["apprenant", "tuteur"]
    })

@app.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request):
    """Page de profil utilisateur"""
    return templates.TemplateResponse("utilisateurs/profile.html", {
        "request": request,
        "title": "Mon Profil - E-LearnX",
        "user": {
            "nom": "Jean Dupont",
            "email": "jean.dupont@email.com",
            "role": "Apprenant",
            "inscrit_depuis": "15 Janvier 2024",
            "cours_suivis": 3,
            "progression_moyenne": 65
        }
    })

# ===== DASHBOARDS =====

@app.get("/dashboard", response_class=RedirectResponse)
async def redirect_dashboard():
    """Redirection vers le dashboard selon le rôle"""
    # Ici normalement on redirigerait selon le rôle de l'utilisateur
    return RedirectResponse(url="/dashboard/apprenant")

@app.get("/dashboard/apprenant", response_class=HTMLResponse)
async def dashboard_apprenant_page(request: Request):
    """Dashboard apprenant"""
    return templates.TemplateResponse("utilisateurs/dashboard_apprenant.html", {
        "request": request,
        "title": "Mon Espace Apprenant - E-LearnX",
        "cours_inscrits": [
            {"id": "1", "titre": "Introduction à Cassandra", "progression": 75, "derniere_session": "Aujourd'hui"},
            {"id": "2", "titre": "FastAPI Avancé", "progression": 30, "derniere_session": "Hier"},
            {"id": "3", "titre": "Redis pour Débutants", "progression": 10, "derniere_session": "Il y a 3 jours"}
        ],
        "recommandations": get_demo_cours()[:2],
        "statistiques": {
            "heures_etude": 42,
            "cours_completes": 2,
            "certificats": 1,
            "streak": 7
        }
    })



@app.get("/dashboard/tuteur", response_class=HTMLResponse)
async def dashboard_tuteur_page(request: Request):
    """Dashboard tuteur"""
    return templates.TemplateResponse("utilisateurs/dashboard_tuteur.html", {
        "request": request,
        "title": "Mon Espace Tuteur - E-LearnX",
        "tuteur_nom": "Jean Dupont",
        "stats": {
            "cours_actifs": 3,
            "eleves_total": 42,
            "messages_non_lus": 5,
            "taux_reussite": 87
        },
        "cours_a_gerer": [
            {
                "id": "1",
                "titre": "Introduction à Cassandra",
                "categorie": "Bases de données",
                "eleves_inscrits": 25,
                "progression_moyenne": 75
            },
            {
                "id": "2",
                "titre": "FastAPI pour Débutants",
                "categorie": "Développement Web",
                "eleves_inscrits": 18,
                "progression_moyenne": 62
            }
        ],
        "demandes_en_attente": [],
        "eleves_attention": [
            {
                "id": "1",
                "nom": "Marie Curie",
                "cours": "Introduction à Cassandra",
                "progression": 25,
                "raison": "Progression lente"
            }
        ],
        "prochaines_sessions": [
            {
                "id": "1",
                "titre": "Session Q&A Cassandra",
                "date": "15 Jan 2024",
                "heure": "14:00",
                "participants": 15,
                "lien": "#"
            }
        ],
        "notifications_count": 3
    })






from datetime import datetime, timedelta

@app.get("/dashboard/admin", response_class=HTMLResponse)
async def dashboard_admin_page(request: Request):
    """Dashboard administrateur"""
    stats = get_demo_stats()
    
    # Ajoutez des données supplémentaires pour le template
    stats.update({
        "cours_populaires": [
            {"nom": "Cassandra Fondamentaux", "categorie": "Bases de données", "tuteur": "Jane Smith", 
             "inscrits": 245, "revenus": "12.2K", "rating": 4.8},
            {"nom": "FastAPI Avancé", "categorie": "Développement Web", "tuteur": "John Doe", 
             "inscrits": 189, "revenus": "11.3K", "rating": 4.9},
            {"nom": "Redis Performance", "categorie": "NoSQL", "tuteur": "Alice Johnson", 
             "inscrits": 156, "revenus": "6.2K", "rating": 4.7},
            {"nom": "Python Data Science", "categorie": "Data Science", "tuteur": "Bob Wilson", 
             "inscrits": 134, "revenus": "6.7K", "rating": 4.6}
        ],
        "total_revenus": "45.2",  # Format pour l'affichage
        "total_etudiants": 1250
    })
    
    return templates.TemplateResponse("admin/dashboard.html", {
        "request": request,
        "title": "Tableau de Bord Administrateur - E-LearnX",
        "stats": stats,
        "last_update": datetime.now().strftime("%H:%M"),
        "notifications_count": 3,
        "alerts_count": 3,
        "activite_recente": [
            {"type": "Inscription", "utilisateur": "Nouvel apprenant - Marie Curie", "date": "10:30"},
            {"type": "Achat", "utilisateur": "Cours Cassandra", "montant": "49.99€", "date": "09:15"},
            {"type": "Connexion", "utilisateur": "Tuteur Jane Smith", "date": "08:45"},
            {"type": "Création", "utilisateur": "Nouveau cours Python", "date": "Hier 16:20"},
            {"type": "Support", "utilisateur": "Ticket #456 résolu", "date": "Hier 14:30"}
        ]
    })

@app.get("/dashboard/admin/stats", response_class=HTMLResponse)
async def admin_stats_page(request: Request):
    """Page de statistiques détaillées"""
    return templates.TemplateResponse("admin/stats.html", {
        "request": request,
        "title": "Statistiques Détaillées - E-LearnX",
        "stats": get_demo_stats(),
        "periode": "30 derniers jours",
        "graphiques": {
            "inscriptions": [45, 52, 38, 67, 49, 55, 60],
            "revenus": [1245, 1567, 1890, 2100, 1980, 2300, 2450],
            "cours_populaires": ["Cassandra", "FastAPI", "Redis", "Python", "MongoDB"]
        }
    })

# ===== PAGES DE DÉMONSTRATION =====

@app.get("/demo/creation-cours", response_class=HTMLResponse)
async def demo_creation_cours(request: Request):
    """Démonstration: Création d'un cours"""
    return templates.TemplateResponse("cours/create.html", {
        "request": request,
        "title": "Démo: Création Cours - E-LearnX",
        "demo_mode": True,
        "scenario": "Tuteur crée un nouveau cours qui sera stocké dans Cassandra"
    })

@app.get("/demo/consultation", response_class=HTMLResponse)
async def demo_consultation(request: Request):
    """Démonstration: Consultation de cours"""
    cours = get_demo_cours()[0]
    return templates.TemplateResponse("cours/detail.html", {
        "request": request,
        "cours": cours,
        "title": "Démo: Consultation - E-LearnX",
        "demo_mode": True,
        "scenario": "Apprenant consulte un cours (cache Redis activé)"
    })

@app.get("/demo/cache", response_class=HTMLResponse)
async def demo_cache(request: Request):
    """Démonstration: Cache Redis"""
    # Page simple pour la démo cache
    return templates.TemplateResponse("demo_cache.html", {
        "request": request,
        "title": "Démo: Cache Redis - E-LearnX",
        "scenario": "Performance avec mise en cache Redis"
    })

@app.get("/demo/progression", response_class=HTMLResponse)
async def demo_progression(request: Request):
    """Démonstration: Progression apprenant"""
    return templates.TemplateResponse("demo_progression.html", {
        "request": request,
        "title": "Démo: Progression - E-LearnX",
        "scenario": "Mise à jour de la progression dans Cassandra et Redis"
    })

@app.get("/demo/statistiques", response_class=HTMLResponse)
async def demo_statistiques(request: Request):
    """Démonstration: Statistiques"""
    return templates.TemplateResponse("admin/stats.html", {
        "request": request,
        "title": "Démo: Statistiques - E-LearnX",
        "demo_mode": True,
        "scenario": "Visualisation temps réel des données avec Redis"
    })

# ===== API ENDPOINTS =====

@app.get("/health")
async def health_check():
    """Vérification de santé de l'API"""
    return {
        "status": "healthy",
        "cassandra": "connected" if services_loaded else "disconnected",
        "redis": "connected" if services_loaded else "disconnected",
        "api": "running",
        "version": "1.0.0",
        "timestamp": "2024-01-15T10:30:00Z"
    }

@app.get("/api/v1/cours")
async def get_courses_api(categorie: Optional[str] = None):
    """API pour récupérer les cours"""
    cours = get_demo_cours()
    if categorie:
        cours = [c for c in cours if categorie.lower() in c["categorie"].lower()]
    return {
        "count": len(cours),
        "results": cours
    }

@app.get("/api/v1/cours/{cours_id}")
async def get_course_api(cours_id: str):
    """API pour récupérer un cours spécifique"""
    cours = get_demo_cours()
    course = next((c for c in cours if c["id_cours"] == cours_id), None)
    if not course:
        return {"error": "Cours non trouvé"}, 404
    return course

@app.get("/api/v1/statistiques")
async def get_statistics_api():
    """API pour les statistiques"""
    stats = get_demo_stats()
    stats.update({
        "api_requests_today": 1245,
        "active_users": 87,
        "average_response_time": "45ms",
        "cache_hit_rate": "92%"
    })
    return stats

# ===== ROUTES DE REDIRECTION ET UTILITAIRES =====

@app.get("/apprenant", response_class=RedirectResponse)
async def redirect_apprenant():
    return RedirectResponse(url="/dashboard/apprenant")

@app.get("/tuteur", response_class=RedirectResponse)
async def redirect_tuteur():
    return RedirectResponse(url="/dashboard/tuteur")

@app.get("/admin", response_class=RedirectResponse)
async def redirect_admin():
    return RedirectResponse(url="/dashboard/admin")

@app.get("/inscription", response_class=RedirectResponse)
async def redirect_inscription():
    return RedirectResponse(url="/register")

# ===== SERVEUR DE FICHIERS STATIQUES =====

@app.get("/static/{path:path}")
async def serve_static(path: str):
    """Servir les fichiers statiques manuellement si nécessaire"""
    static_file = static_dir / path
    if static_file.exists():
        return FileResponse(str(static_file))
    return JSONResponse({"error": "Fichier non trouvé"}, status_code=404)

# ===== PAGE 404 PERSONNALISÉE =====

@app.get("/{full_path:path}")
async def catch_all(request: Request, full_path: str):
    """Capture toutes les routes non définies"""
    logger.warning(f"Route non trouvée: /{full_path}")
    return templates.TemplateResponse("404.html" if (templates_dir / "404.html").exists() else "error.html", {
        "request": request,
        "error": f"Page /{full_path} non trouvée",
        "title": "404 - Page non trouvée"
    }, status_code=404)
 
 
 
 # Ajoutez ces imports en haut du fichier
import uuid
from datetime import datetime

# ===== API SPÉCIFIQUE AU PROJET ACADÉMIQUE =====

@app.get("/api/projet/cours/tuteur/{tuteur_id}")
async def api_cours_par_tuteur(tuteur_id: str):
    """
    1. Afficher tous les cours d'un tuteur
    Conforme à la spécification du projet
    """
    try:
        if services_loaded:
            result = cassandra.get_cours_par_tuteur(tuteur_id)
            return {
                "requete": "Afficher tous les cours d'un tuteur",
                "tuteur_id": tuteur_id,
                "nombre_cours": len(result),
                "cours": result,
                "source": "Cassandra"
            }
        else:
            # Mode démo
            return {
                "requete": "Afficher tous les cours d'un tuteur",
                "tuteur_id": tuteur_id,
                "demo": True,
                "operation": "SELECT * FROM cours WHERE id_tuteur = ?",
                "explication": "En production: Récupération depuis Cassandra"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/projet/progression/{apprenant_id}")
async def api_progression_apprenant(apprenant_id: str, cours_id: str = None):
    """
    2. Afficher la progression d'un apprenant
    Conforme à la spécification du projet
    """
    try:
        if services_loaded:
            result = cassandra.get_progression_apprenant(apprenant_id, cours_id)
            return {
                "requete": "Afficher la progression d'un apprenant",
                "apprenant_id": apprenant_id,
                "cours_id": cours_id,
                "progressions": result,
                "source": "Cassandra"
            }
        else:
            # Mode démo
            return {
                "requete": "Afficher la progression d'un apprenant",
                "apprenant_id": apprenant_id,
                "demo": True,
                "operation": "SELECT * FROM progression WHERE id_apprenant = ?",
                "explication": "En production: Récupération depuis Cassandra"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/projet/progression/{apprenant_id}/{cours_id}")
async def api_update_progression(apprenant_id: str, cours_id: str, progression: int):
    """
    3. Mettre à jour la progression
    Conforme à la spécification du projet
    """
    try:
        if services_loaded:
            success = cassandra.update_progression(apprenant_id, cours_id, progression)
            return {
                "requete": "Mettre à jour la progression",
                "apprenant_id": apprenant_id,
                "cours_id": cours_id,
                "progression": progression,
                "success": success,
                "source": "Cassandra"
            }
        else:
            # Mode démo
            return {
                "requete": "Mettre à jour la progression",
                "demo": True,
                "operation": "UPDATE progression SET progression = ? WHERE id_apprenant = ? AND id_cours = ?",
                "explication": "En production: Mise à jour dans Cassandra"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ===== API REDIS SPÉCIFIQUE =====

@app.post("/api/projet/redis/increment/{cours_id}")
async def api_redis_increment(cours_id: str):
    """
    INCR cours:123:vues
    Conforme à la spécification du projet
    """
    try:
        if services_loaded:
            count = redis.incrementer_vues(cours_id)
            return {
                "commande": "INCR cours:123:vues",
                "cours_id": cours_id,
                "nouvelles_vues": count,
                "source": "Redis"
            }
        else:
            return {
                "commande": "INCR cours:123:vues",
                "demo": True,
                "explication": "En production: Incrémentation du compteur dans Redis"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/projet/redis/video/{video_id}")
async def api_redis_video(video_id: str):
    """
    LPUSH videos_recents video_789
    Conforme à la spécification du projet
    """
    try:
        if services_loaded:
            redis.ajouter_video_recente(video_id)
            return {
                "commande": "LPUSH videos_recents video_789",
                "video_id": video_id,
                "source": "Redis"
            }
        else:
            return {
                "commande": "LPUSH videos_recents video_789",
                "demo": True,
                "explication": "En production: Ajout à la liste des vidéos récentes dans Redis"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/projet/redis/session")
async def api_redis_session(user_data: dict):
    """
    SETEX session:user_15 3600 {nom:'Ali', role:'apprenant'}
    Conforme à la spécification du projet
    """
    try:
        if services_loaded:
            session_id = str(uuid.uuid4())
            redis.set_session_utilisateur(session_id, user_data)
            return {
                "commande": "SETEX session:user_15 3600 {nom:'Ali', role:'apprenant'}",
                "session_id": session_id,
                "user_data": user_data,
                "source": "Redis"
            }
        else:
            return {
                "commande": "SETEX session:user_15 3600 {nom:'Ali', role:'apprenant'}",
                "demo": True,
                "explication": "En production: Stockage de session dans Redis"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/projet/redis/populaire/{cours_id}")
async def api_redis_populaire(cours_id: str, score: float = 1):
    """
    ZADD cours_populaires 1 cours_123
    Conforme à la spécification du projet
    """
    try:
        if services_loaded:
            redis.ajouter_cours_populaire(cours_id, score)
            return {
                "commande": "ZADD cours_populaires 1 cours_123",
                "cours_id": cours_id,
                "score": score,
                "source": "Redis"
            }
        else:
            return {
                "commande": "ZADD cours_populaires 1 cours_123",
                "demo": True,
                "explication": "En production: Ajout aux cours populaires dans Redis"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ===== PAGE DE DÉMONSTRATION DU PROJET =====

@app.get("/projet", response_class=HTMLResponse)
async def projet_page(request: Request):
    """Page de démonstration du projet académique"""
    return templates.TemplateResponse("projet.html", {
        "request": request,
        "title": "Démonstration Mini-Projet E-LearnX",
        "services_loaded": services_loaded
    })
 
 
 
 
 
 
 
 
 
 # ===== ROUTES POST POUR TRAITER LES FORMULAIRES =====

@app.post("/cours/create")
async def create_course_submit(
    request: Request,
    titre: str = Form(...),
    categorie: str = Form(...),
    description: str = Form(...),
    prix: float = Form(...),
    duree: str = Form(...),
    niveau: str = Form(...)
):
    """Traiter la création d'un cours (tuteur)"""
    
    # Générer un ID unique
    cours_id = str(uuid.uuid4())
    tuteur_id = "550e8400-e29b-41d4-a716-446655440000"  # ID de démo
    
    if services_loaded and cassandra:
        try:
            # Insérer dans Cassandra
            cassandra.session.execute("""
                INSERT INTO cours (id_cours, titre, categorie, description, 
                                 id_tuteur, prix, duree, date_creation, niveau)
                VALUES (%s, %s, %s, %s, %s, %s, %s, toTimestamp(now()), %s)
            """, (uuid.UUID(cours_id), titre, categorie, description, 
                  uuid.UUID(tuteur_id), prix, duree, niveau))
            
            # Mettre en cache dans Redis
            cours_data = {
                "id": cours_id,
                "titre": titre,
                "categorie": categorie,
                "description": description,
                "prix": prix,
                "duree": duree
            }
            redis.mettre_en_cache(f"cours:{cours_id}", cours_data)
            
            logger.info(f"✅ Cours créé: {titre} (ID: {cours_id})")
            
            return RedirectResponse(url=f"/cours/{cours_id}", status_code=303)
            
        except Exception as e:
            logger.error(f"❌ Erreur création cours: {e}")
            return templates.TemplateResponse("error.html", {
                "request": request,
                "error": f"Erreur création cours: {e}"
            }, status_code=500)
    else:
        # Mode démo
        logger.info(f"[DÉMO] Cours créé: {titre}")
        return RedirectResponse(url="/cours/list", status_code=303)

@app.post("/inscription/submit")
async def inscription_submit(
    request: Request,
    nom: str = Form(...),
    email: str = Form(...),
    role: str = Form(...),
    niveau: str = Form(None)  # Optionnel pour les apprenants
):
    """Traiter l'inscription d'un utilisateur"""
    
    if role == "apprenant":
        user_id = str(uuid.uuid4())
        
        if services_loaded and cassandra:
            try:
                # Insérer dans Cassandra
                cassandra.session.execute("""
                    INSERT INTO apprenants (id_apprenant, nom, email, niveau, date_inscription)
                    VALUES (%s, %s, %s, %s, toTimestamp(now()))
                """, (uuid.UUID(user_id), nom, email, niveau or "Débutant"))
                
                # Créer une session dans Redis
                session_id = str(uuid.uuid4())
                session_data = {
                    "id": user_id,
                    "nom": nom,
                    "email": email,
                    "role": "apprenant",
                    "niveau": niveau or "Débutant"
                }
                redis.set_session_utilisateur(session_id, session_data)
                
                logger.info(f"✅ Apprenant inscrit: {nom}")
                
                # Rediriger selon le rôle
                return RedirectResponse(url="/dashboard/apprenant", status_code=303)
                
            except Exception as e:
                logger.error(f"❌ Erreur inscription: {e}")
                return templates.TemplateResponse("error.html", {
                    "request": request,
                    "error": f"Erreur inscription: {e}"
                }, status_code=500)
        else:
            # Mode démo
            logger.info(f"[DÉMO] Apprenant inscrit: {nom}")
            return RedirectResponse(url="/dashboard/apprenant", status_code=303)
    
    elif role == "tuteur":
        # Logique similaire pour les tuteurs
        return RedirectResponse(url="/dashboard/tuteur", status_code=303)
    
    else:
        return RedirectResponse(url="/", status_code=303)

@app.post("/progression/update")
async def update_progression_submit(
    request: Request,
    apprenant_id: str = Form(...),
    cours_id: str = Form(...),
    progression: int = Form(...)
):
    """Mettre à jour la progression d'un apprenant"""
    
    if services_loaded and cassandra:
        try:
            # REQUÊTE 3 du projet: Mettre à jour la progression
            success = cassandra.update_progression(apprenant_id, cours_id, progression)
            
            if success:
                # Mettre à jour le cache Redis
                cache_key = f"progression:{apprenant_id}:{cours_id}"
                redis.mettre_en_cache(cache_key, {
                    "apprenant_id": apprenant_id,
                    "cours_id": cours_id,
                    "progression": progression,
                    "date_maj": datetime.now().isoformat()
                })
                
                logger.info(f"✅ Progression mise à jour: {progression}%")
                return JSONResponse({"success": True, "message": "Progression mise à jour"})
            else:
                return JSONResponse({"success": False, "message": "Erreur mise à jour"}, status_code=500)
                
        except Exception as e:
            logger.error(f"❌ Erreur mise à jour progression: {e}")
            return JSONResponse({"success": False, "message": str(e)}, status_code=500)
    else:
        # Mode démo
        logger.info(f"[DÉMO] Progression mise à jour: {progression}%")
        return JSONResponse({"success": True, "message": "Démo: Progression mise à jour"})
 
 
 
 
 
 
 
 
 
 
 
 
 
 
# ===== LANCEMENT DU SERVEUR =====

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 E-LearnX - Plateforme E-Learning")
    print("=" * 60)
    print("📁 Structure détectée:")
    print(f"   • Templates: {templates_dir}")
    print(f"   • Static: {static_dir}")
    print("=" * 60)
    print("🌐 Pages principales:")
    print("   • Accueil:      http://localhost:8000/")
    print("   • Cours:        http://localhost:8000/cours/list")
    print("   • Connexion:    http://localhost:8000/login")
    print("   • Inscription:  http://localhost:8000/register")
    print("=" * 60)
    print("👤 Dashboards:")
    print("   • Apprenant:    http://localhost:8000/dashboard/apprenant")
    print("   • Tuteur:       http://localhost:8000/dashboard/dashboard_tuteur")
    print("   • Admin:        http://localhost:8000/dashboard/admin")
    print("=" * 60)
    print("🔧 API & Outils:")
    print("   • API Docs:     http://localhost:8000/api/docs")
    print("   • Santé API:    http://localhost:8000/health")
    print("=" * 60)
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
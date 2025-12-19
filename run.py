#!/usr/bin/env python3
"""
Script de lancement simplifié pour E-LearnX
"""

import subprocess
import time
import sys
import os

def run_command(command, description):
    """Exécuter une commande avec affichage"""
    print(f"\n{'='*60}")
    print(f"📦 {description}")
    print(f"{'='*60}")
    print(f"Commande: {command}")
    print(f"{'-'*60}")
    
    try:
        result = subprocess.run(command, shell=True, check=False)
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def main():
    print("🚀 LANCEMENT DE E-LEARNX - MINI PROJET")
    print("="*60)
    
    # Option 1: Lancer Docker puis l'app
    print("\nChoisissez une option:")
    print("1. Lancer avec Docker (Cassandra + Redis)")
    print("2. Lancer sans Docker (mode démo)")
    print("3. Quitter")
    
    choice = input("\nVotre choix (1-3): ").strip()
    
    if choice == "1":
        # Lancement avec Docker
        print("\n📦 Démarrage des conteneurs Docker...")
        
        # Démarrer Cassandra et Redis
        run_command("docker-compose up -d", "Démarrage de Cassandra et Redis")
        
        # Attendre que les services soient prêts
        print("\n⏳ Attente du démarrage des services...")
        time.sleep(30)  # Cassandra met du temps à démarrer
        
        # Vérifier l'état
        run_command("docker-compose ps", "État des conteneurs")
        
        # Lancer l'application
        print("\n🚀 Lancement de l'application FastAPI...")
        os.system("python app.py")
        
    elif choice == "2":
        # Lancement sans Docker (mode démo)
        print("\n🎭 Lancement en mode démo (sans bases de données)...")
        os.system("python app.py")
        
    elif choice == "3":
        print("\n👋 Au revoir!")
        sys.exit(0)
    else:
        print("\n❌ Choix invalide")
        sys.exit(1)

if __name__ == "__main__":
    main()
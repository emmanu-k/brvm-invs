"""
Connexion à la base de données.
En local (sans Docker) : sqlite fonctionne aussi, pratique pour tester vite.
En production (Docker) : PostgreSQL, via la variable d'environnement DATABASE_URL
(définie dans docker-compose.yml).
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

URL_BASE_DE_DONNEES = os.getenv(
    "DATABASE_URL",
    "sqlite:///./brvm_local.db",  # valeur par défaut pour développement local
)

arguments_connexion = {}
if URL_BASE_DE_DONNEES.startswith("sqlite"):
    arguments_connexion = {"check_same_thread": False}

moteur = create_engine(URL_BASE_DE_DONNEES, connect_args=arguments_connexion)
SessionLocale = sessionmaker(autocommit=False, autoflush=False, bind=moteur)
Base = declarative_base()

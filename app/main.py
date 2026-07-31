"""
Point d'entrée de production de l'API.
Reprend les endpoints ML (/titres, /recommandation) protégés par
authentification JWT, et le routeur d'authentification
(/auth/inscription, /auth/connexion).

Lancement local : uvicorn app.main:app --reload
Lancement production : voir Dockerfile / docker-compose.yml
"""

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, moteur
from .dependances import obtenir_utilisateur_courant
from .ml import VARIABLES, obtenir_modele
from .modeles_db import Utilisateur
from .routers import auth
from .schemas import IndicateursTitre

# Crée les tables SQL au démarrage si elles n'existent pas encore
Base.metadata.create_all(bind=moteur)

app = FastAPI(title="API Conseil Investissement BRVM")

# En production, restreindre allow_origins à l'origine réelle de l'app / du domaine
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)


@app.get("/sante")
def verifier_sante():
    """Endpoint public (pas d'auth) : utile pour les health-checks Docker/nginx."""
    return {"statut": "ok"}


@app.get("/titres")
def lister_titres(utilisateur: Utilisateur = Depends(obtenir_utilisateur_courant)):
    try:
        df = pd.read_parquet("data/brvm_features.parquet")
    except FileNotFoundError:
        raise HTTPException(status_code=503, detail="Données pas encore disponibles.")

    dernieres_lignes = df.sort_values("date").groupby("symbole").tail(1)
    colonnes = ["symbole", "nom", "cloture", "rendement_1j"] + VARIABLES
    colonnes = [c for c in dict.fromkeys(colonnes) if c in dernieres_lignes.columns]
    resultat = dernieres_lignes[colonnes].copy()
    resultat["variation_pct"] = resultat["rendement_1j"] * 100
    return resultat.to_dict(orient="records")


@app.post("/recommandation")
def obtenir_recommandation(
    indicateurs: IndicateursTitre,
    utilisateur: Utilisateur = Depends(obtenir_utilisateur_courant),
    modele=Depends(obtenir_modele),
):
    try:
        donnees = pd.DataFrame([indicateurs.model_dump()])[VARIABLES]
        probabilite_hausse = modele.predict_proba(donnees)[0][1]

        if probabilite_hausse >= 0.6:
            recommandation = "ACHETER"
        elif probabilite_hausse <= 0.4:
            recommandation = "VENDRE"
        else:
            recommandation = "CONSERVER"

        return {
            "symbole": indicateurs.symbole,
            "recommandation": recommandation,
            "confiance": round(float(probabilite_hausse), 3),
            "avertissement": (
                "Ceci est une estimation statistique automatisée, "
                "pas un conseil financier réglementé."
            ),
        }
    except Exception as erreur:
        raise HTTPException(status_code=400, detail=str(erreur))

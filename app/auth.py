from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from ..database import SessionLocale
from ..dependances import obtenir_session_db, obtenir_utilisateur_courant
from ..modeles_db import Utilisateur
from ..schemas import UtilisateurCreation, UtilisateurPublic, Jeton
from ..securite import hacher_mot_de_passe, verifier_mot_de_passe, creer_jeton_acces

router = APIRouter(prefix="/auth", tags=["authentification"])


@router.post("/inscription", response_model=UtilisateurPublic, status_code=status.HTTP_201_CREATED)
def inscription(donnees: UtilisateurCreation, db: Session = Depends(obtenir_session_db)):
    existe_deja = db.query(Utilisateur).filter(Utilisateur.email == donnees.email).first()
    if existe_deja:
        raise HTTPException(status_code=400, detail="Un compte existe déjà avec cet email.")

    nouvel_utilisateur = Utilisateur(
        email=donnees.email,
        mot_de_passe_hash=hacher_mot_de_passe(donnees.mot_de_passe),
    )
    db.add(nouvel_utilisateur)
    db.commit()
    db.refresh(nouvel_utilisateur)
    return nouvel_utilisateur


@router.post("/connexion", response_model=Jeton)
def connexion(
    formulaire: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(obtenir_session_db),
):
    # OAuth2PasswordRequestForm envoie "username" : on y met l'email
    utilisateur = db.query(Utilisateur).filter(Utilisateur.email == formulaire.username).first()

    if not utilisateur or not verifier_mot_de_passe(formulaire.password, utilisateur.mot_de_passe_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )

    jeton = creer_jeton_acces({"sub": utilisateur.email})
    return Jeton(access_token=jeton)


@router.get("/moi", response_model=UtilisateurPublic)
def profil_courant(utilisateur_courant: Utilisateur = Depends(obtenir_utilisateur_courant)):
    return utilisateur_courant

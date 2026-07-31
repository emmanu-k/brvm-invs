from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .database import SessionLocale
from .modeles_db import Utilisateur
from .securite import decoder_jeton_acces

oauth2_schema = OAuth2PasswordBearer(tokenUrl="auth/connexion")


def obtenir_session_db():
    db = SessionLocale()
    try:
        yield db
    finally:
        db.close()


def obtenir_utilisateur_courant(
    jeton: str = Depends(oauth2_schema),
    db: Session = Depends(obtenir_session_db),
) -> Utilisateur:
    exception_identification = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Identifiants invalides ou expirés",
        headers={"WWW-Authenticate": "Bearer"},
    )

    charge_utile = decoder_jeton_acces(jeton)
    if charge_utile is None or "sub" not in charge_utile:
        raise exception_identification

    utilisateur = db.query(Utilisateur).filter(Utilisateur.email == charge_utile["sub"]).first()
    if utilisateur is None or not utilisateur.actif:
        raise exception_identification

    return utilisateur

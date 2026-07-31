"""
Sécurité : hash des mots de passe (bcrypt via passlib) + JWT (python-jose).

⚠️ SECRET_KEY : en production, cette valeur DOIT venir d'une variable
d'environnement (voir docker-compose.yml), jamais codée en dur ni commitée.
Générez-en une avec : python -c "import secrets; print(secrets.token_hex(32))"
"""

import os
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

CLE_SECRETE = os.getenv("JWT_SECRET_KEY")
if not CLE_SECRETE:
    raise RuntimeError(
        "La variable d'environnement JWT_SECRET_KEY est obligatoire "
        "(voir .env.example / docker-compose.yml)."
    )

ALGORITHME = "HS256"
DUREE_VALIDITE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))  # 1h par défaut

contexte_pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hacher_mot_de_passe(mot_de_passe: str) -> str:
    return contexte_pwd.hash(mot_de_passe)


def verifier_mot_de_passe(mot_de_passe_clair: str, mot_de_passe_hash: str) -> bool:
    return contexte_pwd.verify(mot_de_passe_clair, mot_de_passe_hash)


def creer_jeton_acces(donnees: dict, duree_expiration: timedelta | None = None) -> str:
    a_encoder = donnees.copy()
    expiration = datetime.now(timezone.utc) + (
        duree_expiration or timedelta(minutes=DUREE_VALIDITE_MINUTES)
    )
    a_encoder.update({"exp": expiration})
    return jwt.encode(a_encoder, CLE_SECRETE, algorithm=ALGORITHME)


def decoder_jeton_acces(jeton: str) -> dict | None:
    try:
        return jwt.decode(jeton, CLE_SECRETE, algorithms=[ALGORITHME])
    except JWTError:
        return None

from pydantic import BaseModel, EmailStr, Field


class UtilisateurCreation(BaseModel):
    email: EmailStr
    mot_de_passe: str = Field(min_length=8, description="8 caractères minimum")


class UtilisateurConnexion(BaseModel):
    email: EmailStr
    mot_de_passe: str


class UtilisateurPublic(BaseModel):
    id: int
    email: EmailStr
    actif: bool

    class Config:
        from_attributes = True


class Jeton(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DonneesJeton(BaseModel):
    email: str | None = None


class IndicateursTitre(BaseModel):
    symbole: str
    rendement_1j: float
    moyenne_mobile_5j: float
    moyenne_mobile_20j: float
    volatilite_10j: float
    volume_moyen_10j: float
    ecart_mm5_mm20: float

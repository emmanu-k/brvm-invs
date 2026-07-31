# Guide de déploiement — API BRVM Advisor

## Architecture déployée

```
Internet (HTTPS:443)
        ↓
   [nginx]  ← certificats Let's Encrypt (renouvelés par [certbot])
        ↓ (HTTP interne)
   [api]    ← FastAPI + auth JWT + modèle ML, plusieurs workers gunicorn
        ↓
   [db]     ← PostgreSQL (comptes utilisateurs)

   [scraper] ← conteneur séparé, tourne en continu, relance chaque jour :
              scraping brvm.org -> nettoyage -> ré-entraînement du modèle
```

## Prérequis serveur
- Un VPS (OVH, Scaleway, AWS Lightsail, Contabo...) avec au moins 2 Go de RAM
- Un nom de domaine pointant vers l'IP du serveur (ex: `api.votredomaine.com`
  en enregistrement DNS de type A)
- Docker + Docker Compose installés :
  ```bash
  curl -fsSL https://get.docker.com | sh
  sudo apt install docker-compose-plugin
  ```

## 1. Préparer les fichiers
```bash
git clone <votre-repo> brvm-app && cd brvm-app
cp .env.example .env
nano .env   # renseigner POSTGRES_PASSWORD et JWT_SECRET_KEY réels
```

Générer une clé secrète solide :
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Remplacer `api.votre-domaine.com` par votre vrai domaine dans
`deploiement/nginx/nginx.conf`.

## 2. Premier lancement (sans HTTPS, pour obtenir le certificat)

Certbot a besoin que nginx tourne déjà en HTTP pour valider le domaine.
On démarre donc d'abord sans le bloc SSL :

```bash
docker compose up -d db api nginx
```

Puis on demande le certificat :
```bash
docker compose run --rm certbot certonly \
  --webroot -w /var/www/certbot \
  -d api.votre-domaine.com \
  --email vous@votredomaine.com --agree-tos --no-eff-email
```

## 3. Lancement complet (avec HTTPS actif)
```bash
docker compose up -d
docker compose logs -f api   # vérifier que l'API démarre sans erreur
```

Tester :
```bash
curl https://api.votre-domaine.com/sante
# {"statut":"ok"}
```

## 4. Premier entraînement du modèle
Le dossier `models/` doit contenir un modèle avant que l'API ne démarre
correctement (elle charge `models/modele_xgboost_optimise.joblib` au boot).
Avant le tout premier déploiement, lancez le pipeline une fois en local
(ou dans le conteneur scraper) :
```bash
docker compose run --rm scraper python3 scraping_brvm.py
docker compose run --rm scraper python3 2_nettoyage_preparation.py
docker compose run --rm scraper python3 3_4_entrainement_modele.py
docker compose restart api
```
Ensuite, le service `scraper` répète cette séquence automatiquement chaque jour.

## 5. Mises à jour de l'application
```bash
git pull
docker compose build api scraper
docker compose up -d --no-deps api scraper
```
`--no-deps` évite de relancer inutilement `db` et `nginx`.

## 6. Sauvegardes
La base PostgreSQL (comptes utilisateurs) vit dans le volume Docker
`donnees_postgres`. Sauvegarde simple :
```bash
docker compose exec db pg_dump -U brvm_user brvm > sauvegarde_$(date +%F).sql
```

## 7. Politique de confidentialité (obligatoire Play Store)

Le fichier `deploiement/pages_web/politique_confidentialite.html` est servi
automatiquement par nginx à l'adresse :
```
https://api.votre-domaine.com/politique-confidentialite
```
Voir `deploiement/GUIDE_CONFIDENTIALITE_PLAYSTORE.md` pour la marche à
suivre complète (personnalisation du texte, hébergement, remplissage de la
fiche Play Console et du questionnaire "Sécurité des données").

## 8. Sécurité — points à ne pas oublier
- `.env` ne doit **jamais** être commité (ajoutez-le à `.gitignore`)
- `JWT_SECRET_KEY` doit être longue, aléatoire, et différente entre
  environnements de test et de production
- Limiter `allow_origins` dans `app/main.py` (CORS) à l'origine réelle de
  l'app en production, plutôt que `"*"`
- Envisager un rate-limiting (ex: nginx `limit_req`) sur `/auth/connexion`
  pour se protéger du brute-force de mots de passe
- Le Play Store exige HTTPS : ne jamais pointer l'app Flutter de production
  vers l'URL HTTP interne

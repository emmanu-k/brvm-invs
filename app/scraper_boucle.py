"""
Boucle simple qui déclenche, une fois par jour à l'heure configurée,
le scraping BRVM puis le pipeline ML complet (nettoyage -> entraînement).

Volontairement simple (pas de dépendance à cron dans l'image Docker) :
un `while True` + calcul du temps d'attente jusqu'à la prochaine heure cible.
"""

import os
import subprocess
import sys
import time
from datetime import datetime, timedelta

HEURE_CIBLE = os.getenv("HEURE_SCRAPING", "18:30")  # format HH:MM


def secondes_avant_prochaine_execution(heure_cible: str) -> float:
    maintenant = datetime.now()
    heure, minute = map(int, heure_cible.split(":"))
    prochaine = maintenant.replace(hour=heure, minute=minute, second=0, microsecond=0)
    if prochaine <= maintenant:
        prochaine += timedelta(days=1)
    return (prochaine - maintenant).total_seconds()


def executer_pipeline_quotidien():
    etapes = [
        ["python3", "scraping_brvm.py"],
        ["python3", "2_nettoyage_preparation.py"],
        ["python3", "3_4_entrainement_modele.py"],
    ]
    for etape in etapes:
        print(f"[{datetime.now()}] Exécution : {' '.join(etape)}", flush=True)
        resultat = subprocess.run(etape)
        if resultat.returncode != 0:
            print(f"[{datetime.now()}] ÉCHEC de {' '.join(etape)}, arrêt du pipeline du jour.",
                  file=sys.stderr, flush=True)
            return
    print(f"[{datetime.now()}] Pipeline quotidien terminé avec succès.", flush=True)


if __name__ == "__main__":
    print(f"Scraper démarré — exécution quotidienne prévue à {HEURE_CIBLE}", flush=True)
    while True:
        attente = secondes_avant_prochaine_execution(HEURE_CIBLE)
        print(f"[{datetime.now()}] Prochaine exécution dans {attente/3600:.1f}h", flush=True)
        time.sleep(attente)
        executer_pipeline_quotidien()

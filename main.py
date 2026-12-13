"""Point d'entrée du pipeline météo."""

import argparse

from src.flow import weather_pipeline


def main():
    """Exécute le pipeline météo en mode unique ou planifié."""
    parser = argparse.ArgumentParser(
        description="Pipeline de données météo automatisé avec Prefect"
    )
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="Activer le mode planifié (cron quotidien à 06:00)"
    )
    
    args = parser.parse_args()
    
    if args.schedule:
        print("🚀 Démarrage du pipeline en mode planifié (cron: 0 6 * * *)")
        print("   Le pipeline s'exécutera tous les jours à 06:00")
        print("   Appuyez sur Ctrl+C pour arrêter")
        weather_pipeline.serve(
            name="meteo-quotidien",
            cron="0 6 * * *"
        )
    else:
        print("🚀 Démarrage du pipeline en mode unique")
        result = weather_pipeline()
        print(f"✅ Pipeline terminé : {result} ligne(s) chargée(s)")


if __name__ == "__main__":
    main()

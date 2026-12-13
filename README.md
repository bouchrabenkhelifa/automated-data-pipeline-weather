# Pipeline de Données Météo Automatisé

Mini-pipeline ETL (Extract, Transform, Load) automatisé en Python qui collecte des données météorologiques depuis l'API Open-Meteo, les transforme, valide leur qualité et les charge dans une base SQLite locale. Orchestré avec Prefect pour une exécution fiable et planifiable.

![Schéma du pipeline](docs/pipeline.png)

## Stack Technique

- **Python 3.10+** : Langage principal
- **Prefect** : Orchestration et planification des tâches
- **Pandas** : Manipulation et transformation des données
- **Requests** : Appels API HTTP
- **SQLite** : Base de données locale (entrepôt)
- **Pytest** : Tests unitaires
## Résultats : avant et après ETL

### Avant ETL : données brutes
Données brutes récupérées avec l'API Open-Meteo, au format JSON. Elles sont sauvegardées telles quelles dans `data/raw/` (sortie de l'étape Extract).

![Données brutes](docs/Brut.png)

### Après ETL : base de données SQLite
Données nettoyées, validées par le contrôle qualité et stockées dans la table `weather` de SQLite, prêtes à être exploitées. L'étape Transform a renommé les colonnes, converti les dates et ajouté `city`, `is_rainy` et `ingested_at`.

![Données transformées](docs/SQLite.png)


## Installation

1. **Cloner le projet et créer un environnement virtuel**
   ```bash
   cd meteo-pipeline
   python -m venv .venv
   ```

2. **Activer l'environnement virtuel**
   - Windows PowerShell :
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - Linux/macOS :
     ```bash
     source .venv/bin/activate
     ```

3. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

## Utilisation

### Exécution unique du pipeline

```bash
python main.py
```

Cette commande :
- Extrait les données météo d'Anglet pour les 2 prochains jours
- Transforme les données (nettoyage, nouvelles colonnes)
- Vérifie la qualité des données
- Charge les données dans `data/warehouse.db`

### Exécution planifiée (cron)

```bash
python main.py --schedule
```

Le pipeline s'exécutera automatiquement tous les jours à 06:00.

## Structure du Projet

```
meteo-pipeline/
├── src/
│   ├── __init__.py          # Package Python
│   ├── config.py            # Configuration et constantes
│   ├── extract.py           # Extraction depuis l'API
│   ├── transform.py         # Transformation des données
│   ├── quality.py           # Contrôle qualité
│   ├── load.py              # Chargement dans SQLite
│   └── flow.py              # Orchestration Prefect
├── tests/
│   ├── test_extract.py      # Tests d'extraction
│   ├── test_transform.py    # Tests de transformation
│   ├── test_quality.py      # Tests de qualité
│   └── test_load.py         # Tests de chargement
├── data/
│   ├── raw/                 # Fichiers JSON bruts (ignorés par git)
│   └── warehouse.db         # Base SQLite (ignorée par git)
├── docs/
│   └── pipeline_schema_bleu_jaune.png  # Schéma du pipeline
├── main.py                  # Point d'entrée
├── requirements.txt         # Dépendances Python
├── .gitignore              # Fichiers à ignorer
└── README.md               # Ce fichier
```

## Choix de Conception

### Conservation du JSON brut
Les réponses API sont sauvegardées dans `data/raw/` avant transformation. Cela permet de rejouer une transformation sans rappeler l'API, économisant les appels réseau et préservant l'historique.

### Contrôle qualité strict
Le pipeline vérifie plusieurs règles avant le chargement :
- Absence de valeurs nulles dans les colonnes critiques
- Températures dans une plage réaliste (-40°C à 50°C)
- Précipitations non négatives
- Pas de doublons sur `(city, datetime)`

Si une règle est violée, le flow échoue **avant** le chargement pour éviter de polluer l'entrepôt.

### Upsert idempotent
L'insertion utilise `INSERT OR REPLACE` avec une clé primaire `(city, datetime)`. Relancer le pipeline plusieurs fois pour la même période ne crée aucun doublon : le pipeline est **idempotent**.

### Relances automatiques
La tâche d'extraction est configurée avec `retries=3` et `retry_delay_seconds=10`. En cas d'erreur réseau temporaire, Prefect retente automatiquement l'appel API.

## 🧪 Tests

Lancer les tests unitaires :

```bash
pytest
```

Les tests couvrent :
- Extraction avec mock HTTP
- Transformation et colonnes dérivées
- Règles de contrôle qualité
- Idempotence du chargement

## Vérification

Après exécution, vous pouvez inspecter les données chargées :

```bash
sqlite3 data/warehouse.db "SELECT COUNT(*) FROM weather;"
sqlite3 data/warehouse.db "SELECT * FROM weather LIMIT 5;"
```

Relancez le pipeline et vérifiez que le nombre de lignes reste identique (idempotence).

## Source de Données

**API Open-Meteo** : [https://open-meteo.com/](https://open-meteo.com/)
- Gratuite et sans clé d'API
- Données : température, précipitations, vent
- Prévisions sur 2 jours avec granularité horaire

**Localisation par défaut** : Anglet, France (43.48°N, -1.52°W)

## Pour Aller Plus Loin

### Améliorations possibles

1. **Orchestration avancée** : Migrer vers Apache Airflow pour une UI web et des DAGs complexes
2. **Transformation dbt** : Ajouter dbt pour des transformations SQL modulaires et testables
3. **Entrepôt cloud** : Remplacer SQLite par PostgreSQL, BigQuery ou Snowflake
4. **Alertes** : Configurer des notifications (email, Slack) en cas d'échec du pipeline
5. **Monitoring** : Intégrer Prefect Cloud pour le suivi des exécutions
6. **Multi-villes** : Étendre le pipeline pour collecter plusieurs localisations
7. **Data quality** : Intégrer Great Expectations pour des tests de qualité plus poussés
8. **CI/CD** : Automatiser les tests avec GitHub Actions
9. **Conteneurisation** : Créer un Dockerfile pour déployer le pipeline

### Industrialisation

Pour un environnement de production :
- Variables d'environnement pour la configuration sensible
- Gestion des secrets (API keys, credentials)
- Logs centralisés (ELK, Datadog)
- Métriques de performance et de qualité
- Stratégie de reprise sur erreur
- Documentation des schémas de données

## Licence

Ce projet est un exemple pédagogique. Utilisez-le librement pour apprendre et expérimenter.

## Auteur

Créé dans le cadre d'un projet d'apprentissage des pipelines de données modernes.

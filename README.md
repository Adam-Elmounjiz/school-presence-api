# School Presence API

API REST Flask : gestion d'écoles, d'étudiants et de leur présence selon l'heure de la requête.

Installer les dépendances et créer l'environnement virtuel `.venv`

```bash
uv sync
```

Démarrer en mode debug l'application Flask

```bash
uv run flask --app schoolapi run --debug
```

Lancer les tests

```bash
uv run pytest
```

## Points d'accès

| Méthode | URL | Description | Code |
|---|---|---|---|
| POST | `/school` | Créer une école | 201 |
| GET | `/school/<school_id>` | Récupérer une école | 200 |
| POST | `/school/<school_id>/student` | Créer un étudiant avec ses horaires sur 7 jours | 201 |
| GET | `/school/<school_id>/in` | Étudiants présents à l'heure de la requête | 200 |
| GET | `/school/<school_id>/out` | Étudiants absents à l'heure de la requête | 200 |

Erreurs : `400` si le body est invalide, `404` si l'école n'existe pas.

## Exemples

```json
POST /school
{"name": "EPSI Paris"}
```

```json
POST /school/1/student
{
  "firstname": "Adam",
  "lastname": "Elmounjiz",
  "schedule": [
    {"day": "monday", "arrival": "08:30", "departure": "17:00"},
    {"day": "tuesday", "arrival": "09:00", "departure": "18:00"},
    {"day": "wednesday", "arrival": "08:30", "departure": "12:00"},
    {"day": "thursday", "arrival": "08:30", "departure": "17:00"},
    {"day": "friday", "arrival": "08:30", "departure": "16:00"},
    {"day": "saturday", "arrival": null, "departure": null},
    {"day": "sunday", "arrival": null, "departure": null}
  ]
}
```

Un étudiant est présent si `arrival <= heure de la requête < departure` pour le jour courant. Un jour sans cours se déclare avec `null`.

## Structure

```
schoolapi/
├── __init__.py    create_app
├── db.py          connexion SQLite
├── schema.sql     tables
├── models.py      School, Student, Schedule
├── dtomodels.py   objets renvoyés au client
├── repos.py       requêtes SQL
├── service.py     logique métier
└── routes.py      Blueprint /school
tests/
```

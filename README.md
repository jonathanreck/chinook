# TP SQLAlchemy · Chinook

Implémentation des 12 requêtes SQLAlchemy sur la base Chinook à partir des fichiers CSV du dossier `data/`.

## Structure du projet

- `models.py` : modèles ORM SQLAlchemy (`Artist`, `Album`, `Genre`, `Track`, `Playlist`, `playlist_track`, `InvoiceLine`).
- `database.py` : création de la base SQLite `chinook.db` et import des 7 fichiers CSV de `data/`.
- `exercices.py` : les 12 fonctions correspondant aux questions de `exercices.md`.
- `requirements.txt` : dépendances Python (`sqlalchemy>=2.0`).

## Installation et exécution

```bash
pip install -r requirements.txt
python exercices.py
```

Le script crée et remplit automatiquement `chinook.db` au premier lancement, puis exécute les 12 exercices.

# Backend Django — Système d'Archivage FCE (GARE)

Application web **Django 5.x + PostgreSQL + HTML5 / Tailwind CSS / JavaScript** pour la Gestion des Actes Réglementaires et Écrits (GARE) de la **Compagnie du Chemin de Fer Fianarantsoa-Côte Est (FCE)**.

---

## 1. Démarrage rapide

### Prérequis
- Python 3.10+
- PostgreSQL (base `gare_fce_db`)
- Tesseract OCR installé (pour l'indexation texte des PDF scannés et images)

### Installation
```bash
cd backend
python -m venv venv
# Windows
.\venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

### Base de Données PostgreSQL
1. Vérifiez ou créez la base PostgreSQL `gare_fce_db` :
   ```bash
   python check_pg.py
   ```
2. Configurez `backend/.env` à partir de `backend/.env.example`.

### Migrations et Initialisation
```bash
python manage.py migrate
python initialiser_donnees.py
python create_admin.py
```

### Lancement du serveur Django
```bash
python manage.py runserver
```
Le serveur est accessible sur `http://127.0.0.1:8000/`.
- **Application GARE** : `http://127.0.0.1:8000/`
- **Espace Administrateur FCE** : `http://127.0.0.1:8000/administration/`
- **Django Admin** : `http://127.0.0.1:8000/admin/`

---

## 2. Organisation modulaire (< 200 lignes par fichier)
- `archives/views/` : vues Django découpées par domaine (`auth.py`, `tableau_de_bord.py`, `documents_liste.py`, `documents_crud.py`, `documents_detail.py`, `recherche_ocr.py`, `journal.py`, `admin_*.py`, `ocr_texte.py`, `utils.py`, `assets.py`)
- `templates/` & `templates/partials/` : gabarits HTML5 modulaires et modales réutilisables
- `static/js/` & `static/css/` : scripts JavaScript et configuration Tailwind CSS

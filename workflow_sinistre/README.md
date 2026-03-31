# Workflow Sinistre - Backend

Application de gestion du workflow des dossiers sinistres physiques.

## Stack Technique
- Python 3.12 / Django 5 / Django REST Framework
- PostgreSQL
- JWT Authentication (simplejwt)
- Audit trail complet

## Installation

### 1. Prérequis
- Python 3.12+
- PostgreSQL 14+

### 2. Création de la base de données PostgreSQL
```sql
CREATE DATABASE workflow_sinistre;
CREATE USER postgres WITH PASSWORD 'postgres';
GRANT ALL PRIVILEGES ON DATABASE workflow_sinistre TO postgres;
```

### 3. Installation backend
```bash
cd workflow_sinistre

# Créer l'environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou: venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt

# Configurer l'environnement
cp .env.example .env
# Éditer .env avec vos valeurs

# Créer le dossier logs
mkdir -p logs

# Migrations
python manage.py makemigrations
python manage.py migrate

# Créer le superuser IT Admin
python manage.py createsuperuser

# Charger les données de test (optionnel)
python manage.py seed_data

# Lancer le serveur
python manage.py runserver
```

## Comptes de test (après seed_data)
| Identifiant | Mot de passe | Rôle |
|-------------|-------------|------|
| admin_it | Admin123! | it_admin |
| admin | Admin123! | admin |
| archive1 | Admin123! | archive |
| redac1 | Admin123! | redacteur |

## API Endpoints

### Authentification
- POST `/api/auth/login/` - Connexion
- POST `/api/auth/logout/` - Déconnexion
- POST `/api/auth/token/refresh/` - Rafraîchir le token

### Dossiers
- GET/POST `/api/dossiers/` - Liste / Création
- GET/PATCH/DELETE `/api/dossiers/{id}/` - Détail / MAJ / Suppression

### Demandes
- GET/POST `/api/demandes/` - Liste / Création
- POST `/api/demandes/{id}/traiter/` - Approuver/Refuser

### Mouvements
- GET/POST `/api/mouvements/` - Liste / Création

### Analytics
- GET `/api/analytics/kpis/` - KPIs dashboard
- GET `/api/analytics/evolution/` - Évolution mensuelle

### Administration IT
- `/api/administration/users/` - Gestion utilisateurs
- GET/PATCH `/api/administration/parametres/` - Paramètres

## Documentation API
http://localhost:8000/api/docs/

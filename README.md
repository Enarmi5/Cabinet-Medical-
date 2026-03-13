# 🏥 Projet Cabinet Médical — Django

## GUIDE D'INSTALLATION COMPLET (étape par étape)

---

## ÉTAPE 1 : Installer Python

1. Allez sur https://www.python.org/downloads/
2. Téléchargez la version **Python 3.11** (ou plus récent)
3. Lors de l'installation Windows : ✅ **Cocher "Add Python to PATH"**
4. Vérifiez l'installation :
   ```
   python --version
   ```
   → Doit afficher : `Python 3.11.x`

---

## ÉTAPE 2 : Créer un environnement virtuel

Un environnement virtuel isole les packages de votre projet.

```bash
# Se placer dans le dossier du projet
cd cabinet_medical

# Créer l'environnement virtuel
python -m venv venv

# L'activer (Windows)
venv\Scripts\activate

# L'activer (Mac/Linux)
source venv/bin/activate
```

✅ Vous verrez `(venv)` au début de votre ligne de commande.

---

## ÉTAPE 3 : Installer Django et les dépendances

```bash
pip install -r requirements.txt
```

Ceci installe :
- **Django** : le framework web
- **Pillow** : pour la gestion des images

---

## ÉTAPE 4 : Créer la base de données

Django utilise des **migrations** pour créer les tables automatiquement.

```bash
# Créer les fichiers de migration
python manage.py makemigrations core

# Appliquer les migrations (crée le fichier db.sqlite3)
python manage.py migrate
```

---

## ÉTAPE 5 : Peupler la base avec des données de démonstration

```bash
python populate_db.py
```

Ceci crée des médecins, patients, rendez-vous et consultations de démo.

---

## ÉTAPE 6 : Lancer le serveur de développement

```bash
python manage.py runserver
```

→ Ouvrez votre navigateur sur : **http://127.0.0.1:8000**

---

## COMPTES DE CONNEXION

| Rôle           | Login          | Mot de passe |
|----------------|----------------|--------------|
| Administrateur | admin          | admin123     |
| Réceptionniste | receptionniste | recep123     |
| Dr. El Amrani  | medecin1       | med123       |
| Dr. Bensouda   | medecin2       | med123       |
| Dr. Tazi       | medecin3       | med123       |

---

## INTERFACE ADMIN DJANGO

Pour accéder à l'interface d'administration avancée :
→ **http://127.0.0.1:8000/admin/**
→ Connectez-vous avec : admin / admin123

---

## STRUCTURE DU PROJET

```
cabinet_medical/
│
├── cabinet_medical/          ← Configuration Django
│   ├── settings.py           ← Paramètres (BDD, apps, etc.)
│   ├── urls.py               ← URLs principales
│   └── wsgi.py               ← Point d'entrée WSGI
│
├── core/                     ← Application principale
│   ├── models.py             ← Classes/Tables BDD
│   ├── views.py              ← Logique métier
│   ├── forms.py              ← Formulaires HTML
│   ├── urls.py               ← URLs de l'app
│   └── admin.py              ← Interface admin
│
├── templates/                ← Templates HTML
│   ├── base.html             ← Layout principal (sidebar)
│   ├── core/
│   │   └── dashboard.html
│   ├── patients/
│   │   ├── liste.html
│   │   ├── detail.html
│   │   ├── form.html
│   │   └── dossier_form.html
│   ├── medecins/
│   │   ├── liste.html
│   │   └── detail.html
│   ├── rendez_vous/
│   │   ├── liste.html
│   │   └── form.html
│   ├── consultations/
│   │   ├── liste.html
│   │   ├── detail.html
│   │   ├── form.html
│   │   ├── ordonnance_form.html
│   │   └── ordonnance_detail.html
│   └── registration/
│       └── login.html
│
├── static/                   ← CSS, JS, images
├── media/                    ← Fichiers uploadés (photos)
├── populate_db.py            ← Script de données démo
├── requirements.txt          ← Dépendances Python
└── manage.py                 ← Commandes Django
```

---

## PAGES DISPONIBLES

| URL                            | Description                    |
|--------------------------------|--------------------------------|
| /                              | Page de connexion              |
| /dashboard/                    | Tableau de bord                |
| /patients/                     | Liste des patients             |
| /patients/nouveau/             | Ajouter un patient             |
| /patients/<id>/                | Fiche patient                  |
| /medecins/                     | Liste des médecins             |
| /rendez-vous/                  | Agenda / Rendez-vous           |
| /rendez-vous/nouveau/          | Créer un RDV                   |
| /consultations/                | Liste des consultations        |
| /consultations/nouvelle/       | Nouvelle consultation          |
| /ordonnances/<id>/             | Voir/Imprimer une ordonnance   |
| /admin/                        | Interface administration       |

---

## COMMANDES UTILES

```bash
# Créer un superutilisateur manuellement
python manage.py createsuperuser

# Réinitialiser la base de données
del db.sqlite3                    # Windows
rm db.sqlite3                     # Mac/Linux
python manage.py migrate
python populate_db.py

# Voir toutes les URLs disponibles
python manage.py show_urls        # (nécessite django-extensions)

# Lancer le shell interactif
python manage.py shell
```

---

## PERSONNALISATIONS POSSIBLES

1. **Changer la base de données** : Modifier `DATABASES` dans `settings.py` pour utiliser PostgreSQL ou MySQL
2. **Ajouter des champs** : Modifier les classes dans `models.py` puis relancer `makemigrations` et `migrate`
3. **Ajouter des vues** : Créer la fonction dans `views.py` et ajouter l'URL dans `urls.py`
4. **Styles** : Modifier le CSS dans `templates/base.html`
5. **Déploiement** : Configurer `DEBUG=False`, `ALLOWED_HOSTS`, et un serveur web comme Gunicorn + Nginx

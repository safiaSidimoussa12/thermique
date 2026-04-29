# ThermoCalc — Calcul de Déperditions Thermiques
### TP SIA 2026 · M1-IL · Département Informatique

---

## Logiciels & Versions

| Logiciel     | Version |
|-------------|---------|
| Python      | 3.10+   |
| Flask       | 3.0.3   |
| Flask-SQLAlchemy | 3.1.1 |
| SQLAlchemy  | 2.0.30  |
| SQLite      | intégré Python |

---

## Installation & Lancement

### 1. Cloner / extraire le projet
```
unzip NOM_PRENOM.zip
cd thermique/
```

### 2. Créer un environnement virtuel (recommandé)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 4. Lancer l'application
```bash
python app.py
```

### 5. Accéder à l'interface
Ouvrir le navigateur à l'adresse :
```
http://127.0.0.1:5000
```

---

## Configuration Base de Données

La base de données est **SQLite** (fichier `thermique.db` créé automatiquement au premier lancement).

Pour modifier l'URI de connexion, éditer la ligne dans `app.py` :
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///thermique.db'
```

Pour utiliser MySQL à la place :
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://user:password@localhost/thermique_db'
```

Le fichier `database.sql` contient le schéma complet + données d'exemple importables dans n'importe quel SGBD compatible SQL.

---

## Structure du Projet

```
thermique/
├── app.py              # Application Flask (routes)
├── models.py           # Modèles SQLAlchemy (UML)
├── requirements.txt    # Dépendances Python
├── database.sql        # Export SQL (schéma + données)
├── README.md           # Ce fichier
└── templates/
    ├── base.html           # Template de base
    ├── index.html          # Liste des bâtiments
    ├── batiment_form.html  # Formulaire création bâtiment
    ├── batiment_detail.html # Détail + résultats DPE
    └── add_element.html    # Formulaire ajout élément
```

---

## Fonctionnalités

- ✅ Création de bâtiments avec tous les attributs UML
- ✅ Ajout de murs, ouvrants, planchers, toitures
- ✅ Listes déroulantes avec coefficients K prédéfinis
- ✅ Calcul automatique des déperditions par élément
- ✅ Calcul de la déperdition totale du bâtiment
- ✅ Consommation en kWh/m²/an
- ✅ Classification A → G avec indicateur visuel coloré
- ✅ Jauge DPE (échelle graphique)
- ✅ Suppression de bâtiments / éléments

---

## Formules Implémentées

| Élément  | Formule |
|----------|---------|
| Mur      | `longueur × hauteur × K` |
| Ouvrant  | `surface × K` |
| Plancher | `surface × K` |
| Toiture  | `surface × K` |
| **Total**| Σ(murs) + Σ(planchers) + Σ(ouvrants) + Σ(toitures) |
| **Conso**| `déperdition_totale / surface_bâtiment` |

---

## Copies d'écran

*(Voir dossier `screenshots/` ou lancer l'application)*

---

*Département Informatique — TP SIA 2026*

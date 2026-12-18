# Système de Gestion des Ventes (Python/PySpark)

**Matière :** Architecture Logicielle et Qualité - ISIMA 2ème année (Filière 3)  
**Auteurs :** Valentin Tardy & Alexandre Bannwarth (projet en binôme)  
**Encadrant :** Romain Rochegude (enseignant, sujet fourni)  
**Objectif :** Pipeline de traitement de données (`Nettoyage`, `Enrichissement`, `Agrégation`) utilisant **PySpark**, exposé via une API REST **FastAPI** selon les principes de la Clean Architecture.

## Roadmap 

- [x] Architecture PySpark : mise en place du `Decorator Pattern` pour rendre les transformations modulaires.
- [x] Implémentation des règles : 
    - Nettoyage des données : gestion des `NULL` (suppressions des lignes invalides).
    - `Calcul TTC` : application de la TVA sur le HT.
    - `FiltrageSeuil` : Exclusion des petites ventes.
    - `AgrégationRegion` : sommes des ventes par région.
- [x] Tests unitaires : création de `tests/unit/test_processing.py` pour les tests.
- [x] BDD (Behavior Driven Development) : écriture du fichier en langage Gherkin.
- [x] Steps definition : implémentation de `sales_steps.py` avec Behave.

## Objectif du Projet

Le projet respecte une séparation stricte des responsabilités (validée par des tests d'architecture) :

* **`src/core` (Domaine Métier)** : Contient la logique pure PySpark (Decorators, Pipeline). Indépendant de l'API.
* **`src/api` (Interface)** : Gestion des entrées/sorties (HTTP, JSON) via FastAPI et Pydantic.
* **`tests`** : Stratégie de test complète (Unitaires, BDD Gherkin, Architecture).

## Technologies Clés

* **Traitement :** Python 3.10+, PySpark (RDD/DataFrame)
* **Web API :** FastAPI, Uvicorn, Pydantic
* **Qualité Code :** Black (formatage), Flake8 (linting), Pre-commit
* **Tests :** Pytest, Pytest-Archon (Architecture), Behave (BDD)
* **CI/CD :** GitLab CI (Pipeline automatisé)

---

## Installation & Démarrage

### 1. Pré-requis
Ce projet nécessite **Java 21** (ou 17+) pour le moteur Spark.
Assurez-vous que la variable d'environnement `JAVA_HOME` pointe vers votre JDK.

### 2. Installation

```bash
# Cloner le dépôt
git clone <url_du_repo>
cd <nom_du_dossier>

# Créer l'environnement virtuel
python3 -m venv venv

# Activer l'environnement
source venv/bin/activate   # Sur Linux/Mac
# venv\Scripts\activate    # Sur Windows

# Installer les dépendances
pip install -r requirements.txt

# Installer les hooks de pré-commit (qualité automatique)
pre-commit install

### 3. Commandes utiles (via Taskfile)  
* **Lancer les tests :** `./task test`
* **Lancer l'API :** `./task run-api`
* **Formater le code :** `./task format`
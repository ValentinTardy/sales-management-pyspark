# ADR 001 : Architecture et Stack Technique du Système de Gestion des Ventes

**Date :** 09 Janvier 2026  
**Statut :** Accepté  
**Auteurs :** Valentin Tardy & Alexandre Bannwarth

## 1. Contexte
Le projet consiste à développer une application de traitement de données de ventes. Les besoins incluent le nettoyage, l'enrichissement (calcul TVA), le filtrage et l'agrégation des ventes. Le système doit être robuste, testable, documenté et exposé via une API REST.

Nous devions répondre aux contraintes suivantes :
- Traitement de données potentiellement volumineuses.
- Règles métier évolutives (nettoyage, calculs, filtres).
- Haute qualité logicielle (Tests, CI/CD, Documentation).

## 2. Décisions Techniques

### 2.1 Langage et Frameworks
* **Python 3.11+ :** Choisi pour son écosystème riche en Data et Web.
* **PySpark :** Utilisé pour le moteur de traitement.
    * *Justification :* Permet de traiter des gros volumes de données (Scalabilité) et offre une API SQL-like puissante pour les agrégations. Bien que surdimensionné pour de petits fichiers CSV, il prépare l'application à la charge ("Future-proof").
* **FastAPI :** Choisi pour l'API REST.
    * *Justification :* Plus moderne et performant que Flask. La validation des données via **Pydantic** et la génération automatique de la documentation Swagger (OpenAPI) sont des atouts majeurs pour la maintenabilité.

### 2.2 Architecture Logicielle
Nous avons opté pour une structure modulaire inspirée de l'**Architecture Hexagonale** (Ports & Adapters) :
* `src/core` : Contient la logique métier pure et les transformations PySpark. Elle est indépendante de l'API.
* `src/api` : Couche d'exposition (Adapter) qui reçoit les requêtes HTTP et appelle le Core.
* **Isolation :** Des tests d'architecture (`pytest-archon`) garantissent que le Core n'importe jamais l'API.

### 2.3 Design Pattern : Decorator
Pour les transformations de données (étape 2 du sujet), nous avons implémenté le pattern **Decorator**.
* *Justification :* Permet d'encapsuler chaque règle métier (`NettoyageDonnees`, `CalculTTC`, `FiltrageSeuil`, `AgregationRegion`) dans une classe dédiée. Cela rend le pipeline de traitement composable, lisible et respecte le principe **Open/Closed** (facile d'ajouter une règle sans casser l'existant).

### 2.4 Qualité et Tests
* **Tests Unitaires (`pytest`) :** Pour valider chaque brique technique isolément.
* **BDD (`behave`) :** Pour valider les scénarios métier (Gherkin) et assurer que le code répond aux exigences fonctionnelles.
* **Linting & Formatage (`flake8`, `black`) :** Pour garantir un style de code uniforme et éviter les erreurs courantes.
* **CI/CD (GitLab CI) :** Automatisation des tests et du linting à chaque push pour empêcher les régressions.

## 3. Conséquences
### Positives
* L'application est **modulaire** : on peut changer l'API sans toucher au métier.
* Le code est **autodocumenté** grâce à Swagger et aux tests BDD.
* L'utilisation de PySpark garantit la **performance** sur de gros datasets.

### Négatives
* Complexité initiale plus élevée (mise en place de Spark, structure de fichiers stricte).
* Lourdeur de la JVM (Java) nécessaire pour faire tourner PySpark localement.

## 4. Outils d'Automatisation
* **Taskfile :** Utilisé pour abstraire les commandes complexes (lancement API, tests, formatage) et faciliter la prise en main par un nouveau développeur.

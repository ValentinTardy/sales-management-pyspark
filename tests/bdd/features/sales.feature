Feature: Traitement et Agrégation des Ventes

  En tant qu'utilisateur de l'API de traitement des ventes,
  Je veux obtenir le chiffre d'affaires total agrégé par région,
  Afin de prendre des décisions commerciales éclairées, en ignorant les données invalides et les petites ventes.

  Scenario: Calcul du CA par région pour un jeu de données valide
    Given un fichier CSV nommé "ventes_valides.csv" contenant les données de ventes suivantes:
      | region | prix_HT | taux_TVA |
      | Nord   | 100.00  | 0.20     |
      | Sud    | 200.00  | 0.10     |
      | Nord   | 150.00  | 0.20     |
    When je demande le rapport agrégé avec un seuil de filtrage de 50.0
    Then je devrais recevoir le chiffre d'affaires total suivant par région:
      | region | total_ventes_ttc |
      | Nord   | 300.00           |
      | Sud    | 220.00           |

  Scenario: Gestion des valeurs manquantes et des ventes sous le seuil
    Given un fichier CSV nommé "ventes_completes.csv" contenant les données de ventes suivantes:
      | region | prix_HT | taux_TVA |
      | Est    | 90.00   | 0.10     |
      | Ouest  | 40.00   | 0.20     |  
      | Centre | 120.00  | 0.05     |
      | Nord   | NULL    | 0.20     |
    When je demande le rapport agrégé avec un seuil de filtrage de 50.0
    Then je devrais recevoir le chiffre d'affaires total suivant par région:
      | region | total_ventes_ttc |
      | Est    | 99.00            |
      | Centre | 126.00           |
from behave import given, when, then
from pyspark.sql import SparkSession
from pyspark.sql import types as T
from src.core.processing import run_pipeline
from typing import Dict, List


# Gestion de la session spark dans le contexte


@given('un fichier CSV nommé "{filename}" contenant les données de ventes suivantes:')
def step_given_csv_file(context, filename):

    # Initialisation de la SparkSession

    if not hasattr(context, "spark") or context.spark is None:
        context.spark = (
            SparkSession.builder.appName("BDD Test").master("local[*]").getOrCreate()
        )

    # Préparation des données brutes depuis le tableau Gherkin

    headers: List[str] = context.table.headings
    data_list: List[Dict[str, str]] = [
        dict(zip(headers, row)) for row in context.table.rows
    ]

    # Définition du schéma correspondant aux données d'entrée brutes
    schema = T.StructType(
        [
            T.StructField("region", T.StringType(), True),
            T.StructField("prix_HT", T.DoubleType(), True),
            T.StructField("taux_TVA", T.DoubleType(), True),
        ]
    )

    # Conversion des données Gherkin en format Spark
    data_processed = []
    for row in data_list:
        prix_ht_str = row["prix_HT"]
        taux_tva_str = row["taux_TVA"]

        # Convertir la chaîne "NULL" en None Python pour Spark
        prix_ht_value = float(prix_ht_str) if prix_ht_str != "NULL" else None

        data_processed.append(
            (
                row["region"],
                prix_ht_value,
                float(taux_tva_str),
            )
        )

    # Création du DataFrame Spark initial
    context.input_df = context.spark.createDataFrame(data_processed, schema=schema)


@when("je demande le rapport agrégé avec un seuil de filtrage de {seuil:f}")
def step_when_process_report(context, seuil):
    # Appel de la fonction de pipeline
    df_resultat_spark = run_pipeline(context.input_df, seuil=seuil)

    # Stockage du résultat PySpark converti en liste de dictionnaires Python
    context.output_results = [row.asDict() for row in df_resultat_spark.collect()]


@then("je devrais recevoir le chiffre d'affaires total suivant par région:")
def step_then_verify_report(context):

    # Utilisation de rows et headings pour extraire le tableau attendu
    headers: List[str] = context.table.headings
    expected_results_table: List[Dict[str, str]] = [
        dict(zip(headers, row)) for row in context.table.rows
    ]

    # Parsing du résultat attendu
    expected_parsed: Dict[str, float] = {}
    for row in expected_results_table:
        # Arrondis les valeurs attendues pour la comparaison
        expected_parsed[row["region"]] = round(float(row["total_ventes_ttc"]), 2)

    # Parsing du résultat actuel
    actual_parsed: Dict[str, float] = {}
    for row in context.output_results:
        # S'assurer que les clés existent et arrondir la valeur actuelle
        if "region" in row and "total_ventes_ttc" in row:
            actual_parsed[row["region"]] = round(row["total_ventes_ttc"], 2)

    # Vérification 1: Le nombre de régions correspond
    assert len(expected_parsed) == len(actual_parsed), (
        f"Nombre de régions incorrect. Attendu: {len(expected_parsed)} ({list(expected_parsed.keys())}), "
        f"Reçu: {len(actual_parsed)} ({list(actual_parsed.keys())})."
    )

    # Vérification 2: Les totaux par région correspondent
    for region, expected_total in expected_parsed.items():
        assert (
            region in actual_parsed
        ), f"Région '{region}' attendue mais non trouvée dans le résultat."
        actual_total = actual_parsed[region]

        assert actual_total == expected_total, (
            f"Total pour la région '{region}' incorrect. "
            f"Attendu: {expected_total}, Reçu: {actual_total}."
        )


# Nettoyage après l'exec
def after_all(context):
    if hasattr(context, "spark") and context.spark:
        context.spark.stop()
        print("\nSparkSession arrêtée après les tests BDD.")

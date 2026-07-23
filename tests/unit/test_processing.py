import pytest
from pyspark.sql import SparkSession
from pyspark.sql import types as T
from src.core.decorators import (
    CalculTTC,
    NettoyageDonnees,
    FiltrageSeuil,
    AgregationRegion,
)


@pytest.fixture(scope="session")
def spark_session():
    """Crée une session Spark locale pour les tests."""
    spark = (
        SparkSession.builder.master("local[*]")
        .appName("PySpark Unit Tests")
        .getOrCreate()
    )
    yield spark
    spark.stop()


def test_calculate_ttc_adds_correct_column(spark_session: SparkSession):
    """
    Vérifie que la fonction ajoute correctement la colonne 'prix_TTC'
    et que les valeurs sont calculées correctement (HT * (1 + TVA)).
    """
    input_schema = T.StructType(
        [
            T.StructField("id_vente", T.IntegerType(), True),
            T.StructField("prix_HT", T.DoubleType(), False),
            T.StructField("taux_TVA", T.DoubleType(), False),
        ]
    )

    input_data = [
        (1, 100.00, 0.20),
        (2, 200.00, 0.00),
        (3, 0.00, 0.20),
    ]

    input_df = spark_session.createDataFrame(input_data, schema=input_schema)

    expected_data = [
        (1, 100.00, 0.20, 120.00),
        (2, 200.00, 0.00, 200.00),
        (3, 0.00, 0.20, 0.00),
    ]

    expected_schema = input_schema.add("prix_TTC", T.DoubleType(), False)
    expected_df = spark_session.createDataFrame(expected_data, expected_schema)
    ttc_transformer = CalculTTC()
    actual_df = ttc_transformer.transform(input_df)

    assert (
        actual_df.sort("id_vente").collect() == expected_df.sort("id_vente").collect()
    )
    assert "prix_TTC" in actual_df.columns


def test_data_cleaner_removes_nulls_in_key_columns(spark_session: SparkSession):
    """
    Vérifie que le nettoyeur de données supprime les lignes avec des valeurs nulles
    dans les colonnes critiques.
    """

    input_schema = T.StructType(
        [
            T.StructField("id_vente", T.IntegerType(), True),
            T.StructField("region", T.StringType(), True),
            T.StructField("prix_HT", T.DoubleType(), True),
            T.StructField("taux_TVA", T.DoubleType(), True),
        ]
    )

    input_data = [
        (1, "Nord", 100.00, 0.20),
        (2, "Sud", None, 0.20),
        (3, "Est", 50.00, 0.20),
    ]

    input_df = spark_session.createDataFrame(input_data, schema=input_schema)

    expected_data = [
        (1, "Nord", 100.00, 0.20),
        (3, "Est", 50.00, 0.20),
    ]
    expected_df = spark_session.createDataFrame(expected_data, input_schema)

    cleaner = NettoyageDonnees()
    actual_df = cleaner.transform(input_df)

    actual_ids = [row.id_vente for row in actual_df.collect()]
    expected_ids = [row.id_vente for row in expected_df.collect()]

    assert sorted(actual_ids) == sorted(expected_ids)


SEUIL_MINIMUM = 50.00


def test_filtering_removes_sales_below_threshold(spark_session: SparkSession):
    """
    Vérifie que le filtre retire correctement les ventes dont le prix TTC
    est strictement inférieur au SEUIL_MINIMUM (50.00).
    """
    input_schema = T.StructType(
        [
            T.StructField("id_vente", T.IntegerType(), True),
            T.StructField("prix_TTC", T.DoubleType(), False),
        ]
    )

    input_data = [(1, 100.00), (2, 49.99), (3, 200.00), (4, 50.00)]
    input_df = spark_session.createDataFrame(input_data, schema=input_schema)

    expected_data = [(1, 100.00), (3, 200.00), (4, 50.00)]
    expected_df = spark_session.createDataFrame(expected_data, input_schema)

    filtreur = FiltrageSeuil(seuil_minimum=SEUIL_MINIMUM)
    actual_df = filtreur.transform(input_df)

    assert actual_df.count() == expected_df.count()
    assert sorted(actual_df.collect()) == sorted(expected_df.collect())


def test_aggregation_sums_sales_by_region(spark_session: SparkSession):
    """
    Vérifie que l'agrégation somme correctement les prix_TTC par région.
    """
    input_schema = T.StructType(
        [
            T.StructField("region", T.StringType(), True),
            T.StructField("prix_TTC", T.DoubleType(), False),
        ]
    )

    input_data = [
        ("Nord", 100.00),
        ("Sud", 50.00),
        ("Nord", 200.00),
        ("Sud", 150.00),
    ]
    input_df = spark_session.createDataFrame(input_data, schema=input_schema)

    expected_schema = T.StructType(
        [
            T.StructField("region", T.StringType(), True),
            T.StructField("total_ventes_ttc", T.DoubleType(), True),
        ]
    )
    expected_data = [
        ("Nord", 300.00),
        ("Sud", 200.00),
    ]
    expected_df = spark_session.createDataFrame(expected_data, expected_schema)

    aggregateur = AgregationRegion()
    actual_df = aggregateur.transform(input_df)

    assert actual_df.count() == expected_df.count()
    actual_data_sorted = actual_df.sort("region").collect()
    expected_data_sorted = expected_df.sort("region").collect()

    assert actual_data_sorted == expected_data_sorted

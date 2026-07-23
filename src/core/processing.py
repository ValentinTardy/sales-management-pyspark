from typing import List, Dict, Any
from pyspark.sql import SparkSession, DataFrame, functions as F
from pyspark.sql.types import StructType, StructField, StringType, FloatType

from src.core.decorators import (
    NettoyageDonnees,
    CalculTTC,
    FiltrageSeuil,
    AgregationRegion,
)


def run_pipeline(df: DataFrame, seuil: float = 50.0) -> DataFrame:
    df = NettoyageDonnees().transform(df)
    df = CalculTTC().transform(df)
    df = FiltrageSeuil(seuil_minimum=seuil).transform(df)
    df = AgregationRegion().transform(df)

    return df


def process_sales_data(
    spark: SparkSession, sales_list: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:

    if not sales_list:
        return []

    schema = StructType(
        [
            StructField("id", StringType(), True),
            StructField("region", StringType(), True),
            StructField("prix_ht", FloatType(), True),
            StructField("taux_tva", FloatType(), True),
            StructField("date_vente", StringType(), True),
        ]
    )

    df_raw = spark.createDataFrame(sales_list, schema=schema)

    df_result = run_pipeline(df_raw, seuil=50.0)

    return [row.asDict() for row in df_result.collect()]


def get_total_stats(
    spark: SparkSession, data_path: str = "data/ventes.parquet"
) -> List[Dict[str, Any]]:
    try:
        df_history = spark.read.parquet(data_path)

        df_stats = (
            df_history.groupBy("region")
            .agg(F.sum("total_ventes_ttc").alias("total_ventes_ttc"))
            .orderBy("total_ventes_ttc", ascending=False)
        )

        return [row.asDict() for row in df_stats.collect()]

    except Exception as e:
        print(f"Info lecture historique : {e}")
        return []

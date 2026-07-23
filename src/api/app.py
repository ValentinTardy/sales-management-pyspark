from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from contextlib import asynccontextmanager

# import pandas as pd
from pyspark.sql import functions as F


from src.core.pyspark_utils import get_spark_session
from src.core.processing import process_sales_data, get_total_stats


class SaleRaw(BaseModel):
    id: str
    region: str
    prix_ht: float
    taux_tva: float = 0.20
    date_vente: str


class RegionOutput(BaseModel):
    region: str
    total_ventes_ttc: float


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        app.state.spark = get_spark_session()
        print("SparkSession démarrée avec succès.")
    except Exception as e:
        print(f"Erreur Spark: {e}")
        raise HTTPException(
            status_code=500, detail="Erreur d'initialisation du moteur Spark."
        )

    yield

    if hasattr(app.state, "spark"):
        app.state.spark.stop()
        print("SparkSession arrêtée.")


app = FastAPI(
    title="Système de Ventes Big Data",
    description="API pour ingérer et analyser des ventes avec PySpark",
    lifespan=lifespan,
)


@app.post("/sales", response_model=List[RegionOutput], tags=["Ventes"])
def create_sale(sales: List[SaleRaw]):
    """
    Reçoit une liste de ventes, calcule le total par région et sauvegarde les données.
    """
    spark = app.state.spark

    sales_data = [sale.model_dump() for sale in sales]

    result_stats = process_sales_data(spark, sales_data)

    try:
        df_to_save = spark.createDataFrame(sales_data)
        df_to_save = df_to_save.withColumn(
            "prix_ttc", F.col("prix_ht") * (1 + F.col("taux_tva"))
        )

        df_to_save.write.mode("append").parquet("data/ventes.parquet")
        print("Données sauvegardées avec succès.")
    except Exception as e:
        print(f"Erreur de sauvegarde : {e}")

    return result_stats


@app.get("/stats", tags=["Ventes"])
def read_global_stats():
    """
    Récupère le CA total cumulé depuis le début (lecture historique).
    """
    spark = app.state.spark
    stats = get_total_stats(spark)
    return stats

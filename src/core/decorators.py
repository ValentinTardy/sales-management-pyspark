from pyspark.sql import DataFrame
from pyspark.sql import functions as F


class BaseDecorator:
    """Classe de base pour les transformations PySpark."""

    def transform(self, df: DataFrame) -> DataFrame:
        raise NotImplementedError


class NettoyageDonnees(BaseDecorator):
    """
    Decorator pour le nettoyage des données.
    Supprime les lignes où 'prix_HT' est manquant.
    """

    def transform(self, df: DataFrame) -> DataFrame:
        df_nettoye = df.na.drop(subset=["prix_HT"])
        df_nettoye = df_nettoye.withColumn("prix_HT", F.col("prix_HT").cast("double"))
        df_nettoye = df_nettoye.withColumn("taux_TVA", F.col("taux_TVA").cast("double"))

        return df_nettoye


class CalculTTC(BaseDecorator):
    """Decorator pour calculer le prix TTC."""

    def transform(self, df: DataFrame) -> DataFrame:
        return df.withColumn("prix_TTC", F.col("prix_HT") * (1 + F.col("taux_TVA")))


class FiltrageSeuil(BaseDecorator):
    """Decorator pour filtrer les ventes par un seuil minimum."""

    def __init__(self, seuil_minimum: float):
        self.seuil_minimum = seuil_minimum

    def transform(self, df: DataFrame) -> DataFrame:
        return df.filter(F.col("prix_TTC") >= self.seuil_minimum)


class AgregationRegion(BaseDecorator):
    """Decorator pour agréger les ventes par région."""

    def transform(self, df: DataFrame) -> DataFrame:
        return df.groupBy("region").agg(F.sum("prix_TTC").alias("total_ventes_ttc"))

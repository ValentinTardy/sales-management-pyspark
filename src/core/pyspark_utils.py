import os
from pyspark.sql import SparkSession


def get_spark_session(app_name="SalesSystem"):
    """
    Récupère ou crée une session Spark.
    Compatible avec différents environnements (Local, CI/CD, Collègue).
    """

    java_home = os.environ.get("JAVA_HOME")

    colleague_java_path = "/usr/lib/jvm/jdk-21.0.9-oracle-x64"

    if not java_home and os.path.exists(colleague_java_path):
        print(
            f"DEBUG: Environnement spécifique détecté, utilisation de {colleague_java_path}"
        )
        os.environ["JAVA_HOME"] = colleague_java_path
        current_path = os.environ.get("PATH", "")
        os.environ["PATH"] = f"{colleague_java_path}/bin:{current_path}"

    print(
        f"DEBUG: JAVA_HOME final = {os.environ.get('JAVA_HOME', 'Non défini (System default)')}"
    )

    return SparkSession.builder.appName(app_name).master("local[*]").getOrCreate()

"""Semana 6, Sesion 1, Ejercicio 3: una transformacion del proyecto con Spark.

La misma que hace pandas en modelado/pipeline_proyecto.py (agregar_features):
la columna funder_en_pais_autor (el pais del financiador esta entre los
paises de los autores), agregada por pais del financiador sobre los pares
pertinentes. Al final compara contra pandas. Correr desde psets/proyecto/:

    python procesamiento/job_spark.py
"""

import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

RUTA = "data/processed/pares_proyecto.csv"

spark = SparkSession.builder.appName("grantmatch-funder-pais").master("local[*]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

historico = spark.read.csv(RUTA, header=True, inferSchema=True)
print(f"Particiones de lectura: {historico.rdd.getNumPartitions()}")
print(f"Filas leidas: {historico.count()}")

pais_funder = F.upper(F.coalesce(F.col("funder_country_code"), F.lit("")))
paises_autores = F.split(F.upper(F.coalesce(F.col("author_country_codes"), F.lit(""))), r"\|")
resultado = (
    historico
    .withColumn(
        "funder_en_pais_autor",
        F.when((pais_funder != "") & F.array_contains(paises_autores, pais_funder), 1).otherwise(0),
    )
    .filter(F.col("label") == 1)
    .groupBy("funder_country_code")
    .agg(
        F.count("*").alias("pares_pertinentes"),
        F.avg("funder_en_pais_autor").alias("frac_mismo_pais"),
    )
    .orderBy(F.desc("pares_pertinentes"))
)
resultado.show(10)
resultado.write.mode("overwrite").csv("procesamiento/salida_funder_pais", header=True)

# La misma transformacion con pandas, para comparar.
datos = pd.read_csv(RUTA)
paises = datos["author_country_codes"].fillna("").astype(str).str.upper().str.split("|")
funder = datos["funder_country_code"].fillna("").astype(str).str.upper()
datos["funder_en_pais_autor"] = [int(bool(p) and p in ps) for p, ps in zip(funder, paises)]
pandas_res = (
    datos[datos["label"] == 1].groupby("funder_country_code")["funder_en_pais_autor"]
    .agg(["size", "mean"])
)
spark_res = resultado.toPandas().set_index("funder_country_code")
comun = spark_res.join(pandas_res, how="inner")
diferencia = (comun["frac_mismo_pais"] - comun["mean"]).abs().max()
iguales = (comun["pares_pertinentes"] == comun["size"]).all()
print(f"Paises comparados: {len(comun)} | conteos iguales: {iguales} | diferencia maxima de fraccion: {diferencia:.2e}")

spark.stop()

# Semana 6, Sesión 1: Procesamiento por lotes de datos históricos

> Objetivo de la sesión: procesar los datos históricos de tu proyecto, que no caben en memoria, mediante un job de procesamiento distribuido por lotes.

**Lectura previa de esta sesión:** ["Batch and Streaming in the World of Data Science and Data Engineering"](https://medium.com/capital-one-tech/batch-and-streaming-in-the-world-of-data-science-and-data-engineering-2cc029cdf554), Capital One Tech.

**Referencia de esta sesión:** [Data Engineering Zoomcamp, módulo de batch processing (DataTalksClub)](https://github.com/DataTalksClub/data-engineering-zoomcamp/tree/main/06-batch). Este laboratorio usa Spark en modo local (`local[*]`), sobre los núcleos de tu propia máquina (tu Codespace o tu laptop), sin ningún clúster real: el mismo criterio que ya usó este curso con Docker/Terraform locales (Semana 3), Kestra local (Semana 4) y DuckDB local (Semana 5).

## Requisitos antes de esta sesión

1. **Java 17 y PySpark 3.5.3.** En el Codespace ya vienen instalados. En tu laptop, instala OpenJDK 17 (en Mac, con Homebrew: `brew install openjdk@17`) y después corre `pip install -r requirements.txt` desde la raíz del repositorio, que fija PySpark en la versión 3.5.3 (compatible con Java 8/11/17; la rama 4.x de PySpark exige Java 17 o superior). Verifica con:
   ```
   java -version
   python3 -c "import pyspark; print(pyspark.__version__)"
   ```
2. Ten a mano el archivo histórico real que tu pipeline orquestado de la Semana 4 genera para tu proyecto, y al menos una transformación de pandas que ya escribiste sobre ese archivo en una sesión anterior (Semana 4, Sesión 2, o Semana 5).

**Si ves un error de red al arrancar Spark (`UnknownHostException`) que no te deja ver la salida del programa:** corre el script con la variable de ambiente `SPARK_LOCAL_IP=127.0.0.1` antes del comando, por ejemplo `SPARK_LOCAL_IP=127.0.0.1 python3 mi_job.py`. No es un error de tu código. En el Codespace esta variable ya viene configurada, así que ahí no deberías verlo.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué distingue a un job de procesamiento por lotes (batch) de un job de procesamiento en tiempo real (streaming)?**

Un job batch procesa un conjunto de datos ya acumulado de una sola vez, normalmente programado (cada noche); un job de streaming procesa cada evento a medida que llega, de forma continua y con baja latencia.

**El artículo describe el procesamiento distribuido como una forma de repartir el trabajo entre varias máquinas o núcleos. ¿Qué problema resuelve repartir el trabajo, que un solo proceso de pandas no resuelve?**

El límite de una sola máquina: pandas carga todo en la memoria de un proceso y usa un núcleo. Repartir el trabajo en particiones permite procesar datos que no caben en una máquina y hacerlo en paralelo, en varios núcleos o máquinas.

## Pregunta de apertura

Tu pipeline de la Semana 4 lleva semanas acumulando el histórico de tu proyecto. Un día ese archivo pesa más que la memoria RAM de tu laptop. ¿Qué le pasa exactamente a un script de pandas que intenta leerlo con `pd.read_csv()`, y por qué?

Falla con un `MemoryError`, o el sistema empieza a usar swap y el proceso se vuelve lentísimo o lo mata el sistema operativo. `pd.read_csv()` intenta cargar el archivo completo en RAM, y además pandas ocupa varias veces el tamaño del archivo en memoria.

## Ejercicio 1: ventas por categoría, con Spark

Archivo: [`starter/ejercicio1_spark.py`](./starter/ejercicio1_spark.py), sobre [`starter/ventas.csv`](./starter/ventas.csv): la misma pregunta de la Semana 5 (monto total por categoría), ahora con la API de DataFrames de Spark. El script ya arranca Spark, lee el archivo e imprime cada paso; faltan 4 `TODO`. Córrelo una vez antes de tocar nada:

```
cd laboratorios/semana-06-sesion-01/starter
python3 ejercicio1_spark.py
```

**Respuesta 1 (TODO 1), antes de ver la solución:** con el filtro escrito, `spark.read.csv(...)` y `.filter(...)` todavía no ejecutan nada. ¿En qué línea del script se lee de verdad el archivo?

En la primera acción: `electronica.count()` en el Paso 1. `read.csv` (salvo `inferSchema`, que da una pasada para adivinar tipos) y `filter` solo arman el plan; Spark es perezoso y ejecuta cuando una acción (`count`, `show`, `write`) pide un resultado.

**Respuesta 2 (TODO 2 y 3):** ¿qué método de la API de Spark esperas que sea el equivalente del `GROUP BY` de SQL que usaste con DuckDB? ¿Cuántas filas tendrá `resumen`?

`groupBy(...).agg(...)`. `resumen` tendrá 3 filas, una por categoría: electrónica, hogar y ropa.

**Respuesta 3 (TODO 4):** cuando `resumen.write.csv(...)` corre, ¿esperas un solo archivo `.csv`, como `df.to_csv()` de pandas, o algo distinto?

Algo distinto: una carpeta `resumen_por_categoria/` con un archivo `part-*.csv` por partición y un archivo `_SUCCESS` (más archivos `.crc`), porque cada partición escribe su parte en paralelo.

**Lo que confirmó la salida, TODO por TODO:**

Particiones de lectura: 1. Electrónica: 3 ventas. Resumen: electrónica 3 ventas y 676.5, hogar 5 y 215.23, ropa 4 y 214.92. En `resumen_por_categoria/` apareció un `part-00000-...csv`, `_SUCCESS` y sus `.crc`: con un archivo tan pequeño, una sola partición.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin registro: esta sesión fue antes de que el curso usara este repositorio, y no guardé mi voto.

**Tu razonamiento:**

Sin registro (ver arriba).

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Sin registro (ver arriba).

## Ejercicio 2: costo de envíos por ciudad

Solo o en pareja. Archivo: [`starter/ejercicio2_envios.py`](./starter/ejercicio2_envios.py), sobre [`starter/envios.csv`](./starter/envios.csv). Son los mismos pasos del Ejercicio 1 sobre otro archivo, más uno nuevo (TODO 5): calcular el mismo total con pandas para confirmar el resultado de Spark. Al final, el script imprime una comprobación por TODO: completa los 5 hasta que todas digan `OK`.

```
python3 ejercicio2_envios.py
```

**Respuesta 1:** ¿qué ciudad tiene el costo total más alto, y cuántos envíos quedaron fuera por no estar entregados?

Guayaquil, con 4 envíos y costo total 48.0. Quedaron fuera 4 de los 14 envíos por no estar entregados (quedan 10).

**Respuesta 2:** en el TODO 5, pandas leyó el archivo completo en memoria. ¿Por qué tiene sentido verificar contra pandas en este archivo, y por qué no lo harías con el histórico de la pregunta de apertura, el que ya no cabe en la RAM de tu laptop?

Porque este archivo es pequeño y cabe en memoria: pandas sirve como cálculo independiente para confirmar que la lógica de Spark está bien (96.75 en ambos). Con el histórico que no cabe en RAM, pandas fallaría por memoria; ahí se verificaría sobre una muestra, o con controles agregados como conteos y totales.

**Si terminas antes:** en el Ejercicio 1, `monto_total` de hogar salió `215.23000000000002`. ¿Es un error de Spark? ¿Lo verías también con pandas?

No es un error de Spark: es la representación de punto flotante binario (los decimales como 7.38 no tienen representación exacta). Pandas sumando los mismos `float64` da el mismo resultado; se resuelve redondeando al mostrar o usando tipos decimales.

## Ejercicio 3: reescribe una transformación de tu proyecto como job de Spark

Elige una transformación de pandas que ya escribiste sobre el archivo histórico de tu propio proyecto (una columna calculada, una agregación por categoría), y reescríbela con la API de DataFrames de Spark. Parte de la plantilla [`plantilla-spark/construir_job_spark.py`](./plantilla-spark/construir_job_spark.py), que trae los `TODO` marcados en vez del script en blanco: cópiala a `psets/proyecto/procesamiento/job_spark.py` y complétala ahí.

### Paso 1: lee tu archivo con Spark (5 minutos)

Reemplaza la ruta del archivo histórico real de tu proyecto.

`psets/proyecto/procesamiento/job_spark.py`, sobre `data/processed/pares_proyecto.csv`. Spark lo leyó en 4 particiones: 100.000 filas.

### Paso 2: reescribe tu transformación (10 minutos)

Con `withColumn()` para la columna calculada y `groupBy().agg()` para la agregación, reproduce exactamente el mismo cálculo que ya hacías con pandas.

La columna `funder_en_pais_autor` (el país del financiador está entre los de los autores), igual que `agregar_features` de `modelado/pipeline_proyecto.py`, agregada por país del financiador sobre los pares pertinentes. Responde en qué países de financiador los awards se quedan con autores del mismo país.

### Paso 3: corre el job y compara contra pandas (5 minutos)

Confirma que el resultado de Spark coincide con el resultado que ya conocías de pandas.

Estados Unidos 18.795 pares pertinentes (92.9 % del mismo país), China 11.361 (96.0 %), Reino Unido 3.857 (89.5 %). Coincidió exactamente con pandas en los 96 países: mismos conteos y diferencia máxima de fracción 0. Lo que no esperaba: 2.340 pares pertinentes sin país de financiador (`NULL`).

## Antes de la próxima sesión

Ya reescribiste una transformación de tu proyecto para que corra en particiones, sobre un histórico ya acumulado.

Pregunta: hoy procesaste un histórico ya acumulado, de una sola vez. ¿Qué pasa si tu proyecto necesita reaccionar a cada dato nuevo apenas llega, sin esperar a que se acumule un lote?

Hace falta procesamiento en streaming: un sistema de mensajes como Kafka recibe cada evento apenas ocurre y consumidores lo procesan uno a uno (o en micro-lotes), en vez de esperar a la corrida nocturna.

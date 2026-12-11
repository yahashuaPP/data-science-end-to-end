# Semana 4, Sesión 2: Calidad de datos, diagnóstico y limpieza de los datos

> Objetivo de la sesión: diagnosticar problemas de calidad en el dataset de tu proyecto (duplicados, valores faltantes, inconsistencias de esquema) y justificar qué estrategia de limpieza aplica a cada uno.

**Lectura previa de esta sesión:** ["An Introduction to Data Quality"](https://medium.com/towards-data-science/an-introduction-to-data-quality-951cc6fe0274), Towards Data Science / Medium.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 3, Data Engineering Fundamentals (Chip Huyen).

## Requisitos antes de esta sesión

Confirma que tienes pandas (ya viene en el Codespace; en tu laptop, `pip install -r requirements.txt` desde la raíz del repositorio) y acceso al dataset real de tu proyecto, aunque sea en una versión parcial o de muestra.

Los laboratorios de hoy son notebooks de Jupyter (`.ipynb`), los primeros del curso: un diagnóstico es algo que lees para decidir, no algo que corre solo en el pipeline. En el Codespace, ábrelos desde el explorador de VS Code y, la primera vez, elige el kernel de Python 3.11 (sección "Notebooks y scripts" del README de la raíz del repositorio).

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿por qué un modelo puede entrenar sin ningún error y producir métricas razonables, aunque los datos de entrada tengan problemas serios de calidad?**

Porque el modelo no sabe si un dato está mal: aprende de lo que recibe. Duplicados, faltantes rellenados o valores mal codificados no producen errores de ejecución, solo sesgan lo que aprende, y las métricas se calculan sobre los mismos datos con problemas.

**El artículo distingue varias dimensiones de calidad de datos. ¿Cuál te parece más difícil de detectar solo con un vistazo rápido al dataset, sin código?**

La consistencia: el mismo dato escrito de formas distintas (fechas día/mes y mes/día, categorías con mayúsculas distintas, unidades mezcladas). Cada valor parece válido por sí solo; el problema solo se ve comparando filas.

## Pregunta de apertura

Tu modelo entrena sin ningún error, y las métricas se ven razonables. ¿Eso significa que los datos de entrada estaban bien?

No. Que no haya errores solo dice que los tipos y formas eran aceptables para el código. Los datos pueden tener duplicados, faltantes disfrazados o fechas mal interpretadas, y las métricas se calculan sobre esos mismos datos, así que también pueden estar infladas.

## Ejercicio 1: diagnóstico completo de un archivo de sensores

Notebook: [`starter/ejercicio1_diagnostico.ipynb`](./starter/ejercicio1_diagnostico.ipynb), sobre [`starter/lecturas_sensores.csv`](./starter/lecturas_sensores.csv). Ya lee el archivo, muestra cada paso y guarda el resultado; faltan las líneas que hacen el diagnóstico, marcadas como `TODO 1` a `TODO 4`. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1), antes de ver la solución:** sin el TODO 1, el notebook dice que quedan 10 filas. Mirando el CSV, ¿cuántas esperas que queden después de quitar las filas repetidas, y con qué método de pandas las contarías antes de quitarlas?

Espero 8: hay 2 filas repetidas (S2 del 1 de febrero y S4 del 2 de febrero). Las contaría con `datos.duplicated().sum()` antes de `drop_duplicates()`.

**Respuesta 2 (TODO 2 y 3):** `isna()` va a contar 1 temperatura faltante. ¿Cuántas esperas después de convertir `temperatura` a número con `errors="coerce"`, y de dónde sale la diferencia?

2: además del vacío de S5, el texto `N/D` de S3 no cuenta como faltante para `isna()` porque es un texto; al convertir con `errors="coerce"` pasa a NaN.

**Respuesta 3 (TODO 4):** sin el TODO 4, el notebook convierte las fechas con `pd.to_datetime` sin indicar formato. ¿Qué fecha le asignó a S3 (`01/02/2026`) y a S8 (`03/02/2026`)? ¿Apareció algún error?

`pd.to_datetime` sin formato lee mes/día: a S3 (`01/02/2026`) le asigna el 2 de enero y a S8 (`03/02/2026`) el 2 de marzo, en vez del 1 y el 3 de febrero. No apareció ningún error: la fecha equivocada pasa en silencio.

**Lo que confirmó la salida, TODO por TODO:**

Duplicados: 2, quedan 8 filas. Faltantes de temperatura: 1 antes de convertir y 2 después (`N/D`). Con el formato explícito por grupo, todas las fechas quedan en febrero. Lo que no esperaba: que la fecha mal leída no diera ningún error.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin registro: esta sesión fue antes de que el curso usara este repositorio, y no guardé mi voto.

**Tu razonamiento:**

Sin registro (ver arriba).

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Sin registro (ver arriba).

## Ejercicio 2: pedidos de una tienda

Solo o en pareja. Notebook: [`starter/ejercicio2_pedidos.ipynb`](./starter/ejercicio2_pedidos.ipynb), sobre [`starter/pedidos_tienda.csv`](./starter/pedidos_tienda.csv). Son los mismos pasos del Ejercicio 1 sobre otro archivo, más uno nuevo (TODO 5). La última celda imprime una comprobación por TODO: completa los 5 hasta que todas digan `OK`.

**Respuesta 1:** la columna `monto` usa dos marcadores distintos para un dato que no existe. ¿Cuáles son, y cuántos de ellos contó `isna()` antes de convertir?

`sin dato` y `-`. `isna()` no contó ninguno antes de convertir (0 faltantes en `monto`), porque ambos son texto; después de `to_numeric(errors="coerce")` quedan 2.

**Respuesta 2:** después de quitar los duplicados, el TODO 5 encuentra un `pedido_id` que todavía aparece dos veces. ¿Por qué `duplicated()` no lo marcó? ¿Qué necesitarías saber del negocio para decidir cuál de las dos filas conservar?

P07 aparece dos veces con montos distintos (18.40 y 19.40), y `duplicated()` solo marca filas idénticas en todas las columnas. Para elegir necesitaría saber cuál es la fuente de verdad: si una fila es una corrección posterior del pedido, el monto que se cobró realmente, o la fecha de actualización de cada registro.

**Si terminas antes:** `cantidad` también tiene faltantes, pero `dtypes` la muestra como `float64` aunque todas sus cantidades son enteras. ¿Por qué?

Porque en pandas los faltantes (`NaN`) son un valor de punto flotante, y una columna de enteros con NaN pasa a `float64`. Para enteros con faltantes existe el tipo `Int64`.

## Ejercicio 3: diagnóstico del dataset de tu proyecto

Copia la plantilla [`plantilla-diagnostico/diagnostico_proyecto.ipynb`](./plantilla-diagnostico/diagnostico_proyecto.ipynb) a `psets/proyecto/calidad/`. Ahí corres sobre tu propio dataset las mismas verificaciones de los Ejercicios 1 y 2 (`duplicated()`, `isna()`, `dtypes`, conversión con `errors="coerce"`, revisión manual de formatos mezclados), y documentas lo que encuentres en las celdas de texto, debajo de la verificación que lo muestra.

El resultado de hoy es el diagnóstico documentado y justificado, no todavía la limpieza completa implementada: antes de corregir hay que entender qué se está corrigiendo y por qué, como muestra el ConcepTest de esta sesión. La limpieza que decidas aquí pasa a un script de tu pipeline en la Semana 7.

### Paso 1: corre las verificaciones (10 minutos)

Reemplaza la ruta del archivo y corre las celdas de código de cada sección. En la sección de esquema, agrega las conversiones que necesiten tus columnas, adaptando el código de los Ejercicios 1 y 2.

### Paso 2: revisa manualmente lo que el código no captura solo (5 minutos)

Duplicados, faltantes y tipos se detectan con código; los formatos mezclados (fechas, categorías escritas de más de una forma, unidades distintas) muchas veces requieren mirar los valores distintos de una columna (`datos["columna"].unique()`) para notarlos. La celda de valores faltantes ya los muestra para cada columna de texto.

### Paso 3: documenta el diagnóstico (5 minutos)

Responde las preguntas de cada sección del notebook. Para cada problema encontrado, documenta la estrategia que aplicarías y por qué, no solo que el problema existe. Antes de hacer commit, reinicia el kernel y corre todo.

**Ruta de tu notebook de diagnóstico en tu fork:**

En GrantMatch el diagnóstico no quedó en un notebook: es el perfilado `psets/proyecto/warehouse/dbt/analyses/data_quality_profile.sql` (duplicados, faltantes y valores inválidos, con ids A01-A15, F01-F03, T01-T02, W01-W09), resumido en `psets/proyecto/calidad/README.md`. La limpieza correspondiente vive en `warehouse/dbt/models/silver/`.

## Antes de la próxima sesión

Ya diagnosticaste los problemas de calidad de tu dataset.

Pregunta: ¿cómo decides, con evidencia y no solo con intuición, qué variables de ese dataset ayudan a predecir lo que tu proyecto necesita predecir, y cuáles solo parecen ayudar?

Con evidencia medida en datos que el modelo no vio: correlación o información mutua con la etiqueta, importancia por permutación sobre validación, y comparar el desempeño con y sin la variable. También descartar variables que filtran el futuro (target leakage) aunque parezcan predecir muy bien.

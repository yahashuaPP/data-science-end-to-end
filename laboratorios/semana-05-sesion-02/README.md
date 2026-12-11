# Semana 5, Sesión 2: Modelado analítico (analytics engineering)

> Objetivo de la sesión: construir un modelo de datos en capas (staging, intermedia, marts) con pruebas y documentación para los datos de tu proyecto.

**Lectura previa de esta sesión:** ["What is analytics engineering?"](https://www.getdbt.com/blog/what-is-analytics-engineering), dbt Labs.

**Referencia de esta sesión:** [dbt, documentación oficial](https://docs.getdbt.com/docs/introduction). Este laboratorio usa `dbt-duckdb`, el adaptador que conecta dbt al mismo warehouse de DuckDB que construiste la sesión pasada: dbt corre igual de local que DuckDB, sin ningún servicio ni cuenta adicional.

## Requisitos antes de esta sesión

1. **El warehouse de DuckDB de la Sesión 1**, con los datos de tu proyecto ya cargados (el archivo `.duckdb` del Ejercicio 3 de la sesión pasada).
2. **dbt con el adaptador de DuckDB:** ya viene en el Codespace. En tu laptop, instálalo con `pip install -r requirements.txt` desde la raíz del repositorio. Verifica con:
   ```
   dbt --version
   ```
   Deberías ver `duckdb` listado en la sección de plugins.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué hace un analytics engineer que no hace ni un ingeniero de datos puro ni un analista puro?**

Se ubica entre los dos: transforma los datos ya cargados en el warehouse en modelos limpios, probados y documentados, con prácticas de ingeniería de software (versionado, pruebas, revisión), listos para que los analistas los consulten. No construye la ingesta ni se limita a responder preguntas puntuales.

**El artículo describe el flujo de trabajo de dbt (escribir SQL, dbt lo convierte en tablas o vistas). ¿Qué gana ese SQL por vivir dentro de un proyecto de dbt en vez de pegarse directo en una consola de SQL?**

Queda versionado en git, se ejecuta siempre igual con `dbt run`, puede referirse a otros modelos con `ref()` (dbt arma el orden de dependencias), se prueba con `dbt test` y se documenta. Una consulta pegada en la consola no tiene nada de eso.

## Pregunta de apertura

Imagina un solo archivo SQL de 200 líneas: limpia los datos crudos, calcula columnas de negocio, une varias tablas y agrega el resultado final, todo en una sola consulta con subconsultas anidadas. Funciona. ¿Por qué no dejarlo así?

Porque nadie más puede reutilizar sus partes, es difícil de probar paso por paso y de depurar, y cualquier cambio obliga a tocar todo el archivo. Separado en capas, cada paso se prueba y se reutiliza por su cuenta.

## Ejercicio 1: pedidos por ciudad, en tres capas

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/), un proyecto de dbt completo sobre las mismas tablas de la Sesión 1. Ya corre de principio a fin, pero cada capa tiene un `TODO`: staging con `select *`, sin prueba sobre `stg_pedidos`, un modelo intermedio que lee las tablas crudas por su nombre, y un mart sin agregar. Córrelo una vez antes de tocar nada:

```
cd laboratorios/semana-05-sesion-02/starter/ejercicio1
python3 cargar_raw.py
dbt run --profiles-dir .
dbt test --profiles-dir .
```

**Respuesta 1 (TODO 1), antes de ver la solución:** si `stg_pedidos` solo selecciona columnas de `raw_pedidos`, sin ningún cálculo, ¿qué sentido tiene un modelo aparte en vez de consultar `raw_pedidos` directamente?

Es el único lugar que toca la tabla cruda: si mañana cambia un nombre de columna en `raw_pedidos`, se corrige en `stg_pedidos` y el resto del proyecto no se entera. Además documenta explícitamente qué columnas usa el proyecto.

**Respuesta 2 (TODO 2):** ¿sobre qué columna de `stg_pedidos` pondrías la prueba `unique`? ¿Qué tendría que pasar en `pedidos.csv` para que falle?

Sobre `id_pedido`. Fallaría si `pedidos.csv` tuviera dos filas con el mismo `id_pedido`, por ejemplo un pedido cargado dos veces.

**Respuesta 3 (TODO 3):** mira el orden en que `dbt run` construyó los modelos. ¿Por qué `int_pedidos_con_cliente` salió primero, antes que los modelos de staging de los que depende? ¿Qué cambia con `ref()`?

Sin `ref()`, dbt no sabía que `int_pedidos_con_cliente` dependía de staging, porque leía `raw_pedidos` y `raw_clientes` por su nombre, y lo construyó sin ese orden. Con `ref()` dbt arma el grafo de dependencias y construye primero `stg_clientes` y `stg_pedidos`, después el intermedio y al final el mart.

**Respuesta 4 (TODO 4):** si mañana cambias cómo se calcula `monto_total` en el modelo intermedio, ¿tienes que tocar también el mart?

No. El mart lee `monto_total` del modelo intermedio con `ref()`, así que el cambio se propaga solo en el siguiente `dbt run`.

**Lo que confirmó la salida, TODO por TODO:**

Antes del TODO 3, `int_pedidos_con_cliente` no dependía de staging. Después: `stg_clientes`, `stg_pedidos`, `int_pedidos_con_cliente`, `marts_ventas_por_ciudad`. `dbt test`: 4 PASS. El mart quedó en Quito 5 pedidos y 2324.5, Guayaquil 3 y 994.5, Cuenca 2 y 126.0: los mismos números del Ejercicio 1 de la Sesión 1.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin registro: esta sesión fue antes de que el curso usara este repositorio, y no guardé mi voto.

**Tu razonamiento:**

Sin registro (ver arriba).

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Sin registro (ver arriba).

## Ejercicio 2: ventas por categoría, en tres capas

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/), las ventas y productos de la Sesión 1 (con una diferencia en `ventas.csv` que vas a encontrar con una prueba). Son las mismas cuatro capas del Ejercicio 1 (TODO 1 a 4), más uno nuevo (TODO 5). Después de cada cambio, corre:

```
python3 cargar_raw.py
dbt run --profiles-dir .
dbt test --profiles-dir .
python3 comprobar.py
```

`comprobar.py` imprime `OK` o `revisa` por cada TODO: complétalos hasta que todos digan `OK`.

**Respuesta 1:** ¿qué prueba falló primero, y qué fila de `ventas.csv` la hizo fallar?

`unique_stg_ventas_id_venta`: la venta 4 (P1, 2026-04-02, 5 unidades) está dos veces en `ventas.csv`.

**Respuesta 2 (TODO 5):** corregiste la causa en `stg_ventas`, no en `ventas.csv`. ¿Por qué ahí y no en el archivo, si el archivo es el que está mal?

Porque el archivo es la fuente cruda y se vuelve a generar: si lo arreglo a mano, la próxima carga trae el error de nuevo y la corrección se pierde sin dejar rastro. En `stg_ventas` la corrección queda versionada, documentada y se aplica en cada corrida.

**Si terminas antes:** sin el TODO 5, ¿cuánto daba el monto de papelería en el mart, y cuánto da después? ¿Qué habría pasado con ese número si nadie hubiera escrito la prueba?

Sin el TODO 5, papelería daba 122.0 (la venta 4 se contaba dos veces: 5 × 2.5 de más); después da 109.5. Sin la prueba, el número inflado habría llegado al reporte sin ningún error.

## Ejercicio 3: modela en capas los datos de tu propio proyecto

Usa el mismo patrón de los Ejercicios 1 y 2 (staging, intermedia, marts), aplicado a la tabla que cargaste a tu warehouse en la Sesión 1. Parte de la plantilla [`plantilla-dbt/`](./plantilla-dbt/), que trae los `TODO` marcados en cada archivo en vez del proyecto en blanco: copia la carpeta completa a `psets/proyecto/warehouse/dbt/` y trabaja ahí, al lado del `.duckdb` de la Sesión 1.

### Paso 1: staging (7 minutos)

Renombra `models/staging/stg_TODO.sql` a `stg_<tu_tabla>.sql`, selecciona las columnas de tu tabla cruda, y agrega al menos una prueba (`unique` o `not_null`) en `schema.yml` sobre la columna que identifica cada fila.

En GrantMatch el proyecto de dbt ya estaba hecho sobre Snowflake (PSet 2), en `psets/proyecto/warehouse/dbt/`. Las capas se llaman bronze, silver y gold en vez de staging, intermedia y marts. Staging equivale a `models/silver/` (por ejemplo `slv_awards.sql`), con pruebas `unique` y `not_null` sobre las llaves en `silver/schema.yml`.

### Paso 2: intermedia y marts (13 minutos)

Renombra y completa `models/intermedia/int_TODO.sql` con una transformación o combinación de tablas de staging (usando `{{ ref(...) }}`), y `models/marts/marts_TODO.sql` con la agregación final que responda una pregunta real de tu proyecto.

Gold (`models/gold/`): dimensiones (`dim_award`, `dim_work`, `dim_funder`, ...) y las tablas de hechos `fact_awards` y `fact_award_works`. `fact_award_works` responde qué publicaciones reconocen cada award, que es la etiqueta del modelo.

Corre y prueba tu proyecto:

```
dbt run --profiles-dir .
dbt test --profiles-dir .
```

Este lab no lo corrí con la plantilla de DuckDB. El proyecto de dbt corre con `dbt build` desde el flow de Kestra, y tiene pruebas propias en `warehouse/dbt/tests/` (por ejemplo `assert_fact_awards_preserves_grain.sql`).

## Antes de la próxima sesión

Ya tienes tus datos organizados en capas, con pruebas que fallan si algo se rompe.

Pregunta: todo lo que hiciste hasta ahora (warehouse, capas, pruebas) asume que tus datos caben enteros en la memoria de tu computadora. ¿Qué pasa el día en que el historial completo de tu proyecto ya no cabe?

No cabe en memoria: pandas o DuckDB en una sola máquina se quedan sin RAM, o tardan demasiado. Hace falta procesamiento distribuido, como Spark, que reparte los datos en particiones entre varios procesos o máquinas y los procesa en paralelo.

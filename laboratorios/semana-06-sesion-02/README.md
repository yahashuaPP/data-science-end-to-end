# Semana 6, Sesión 2: Procesamiento en tiempo real: ¿lo necesita el proyecto?

> Objetivo de la sesión: decidir si tu proyecto necesita procesamiento en tiempo real, y producir/consumir un flujo simple de eventos con una herramienta de streaming.

**Lectura previa de esta sesión:** ["Introduction to Streaming for Data Scientists"](https://huyenchip.com/2022/08/03/stream-processing-for-data-scientists.html), Chip Huyen.

**Referencia de esta sesión:** ["Batch or Stream? The Eternal Data Processing Dilemma" (Towards Data Science)](https://towardsdatascience.com/batch-or-stream-the-ethernal-data-processing-dilemma/). Este laboratorio usa Redpanda en vez de Apache Kafka con Zookeeper: un solo binario que habla el mismo protocolo de red que Kafka, así que cualquier cliente de Kafka (incluida la librería de Python de este laboratorio) se conecta sin cambios. Es el mismo criterio que ya usó este curso con DuckDB en vez de BigQuery (Semana 5): la herramienta real de la industria es la referencia, y el laboratorio usa la alternativa más simple de levantar en una sola laptop sin perder compatibilidad de protocolo. La misma edición de Data Engineering Zoomcamp que ya sirve de referencia a este curso usa Redpanda en su propio módulo de streaming.

## Requisitos antes de esta sesión

1. **Docker y Docker Compose**, los mismos de la Semana 3.
2. **El cliente de Python para Kafka (`kafka-python`):** ya viene en el Codespace. En tu laptop, instálalo con `pip install -r requirements.txt` desde la raíz del repositorio.
3. Levanta Redpanda desde este laboratorio:
   ```
   docker compose up -d
   ```
   El archivo [`starter/docker-compose.yml`](./starter/docker-compose.yml) levanta un solo broker de Redpanda, escuchando en el puerto `9092`, el mismo puerto estándar de Kafka. Verifica que el contenedor arrancó con `docker compose ps`.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué gana un sistema al procesar eventos uno por uno o en microlotes, frente a esperar y procesarlos todos juntos?**

Latencia baja: cada evento se procesa poco después de ocurrir, así que las decisiones se toman con datos frescos en vez de esperar a que se acumule y corra el lote.

**El artículo advierte que streaming no es gratis: agrega complejidad operativa real. ¿Qué tipo de complejidad menciona, comparado con un job de batch?**

Complejidad operativa: un broker y consumidores que tienen que estar siempre encendidos, manejo de eventos que llegan tarde, duplicados o desordenados, control de offsets y estado, y monitoreo continuo. Un job batch corre, termina y se vuelve a correr si falla.

## Caso de apertura

Un compañero de clase construye un sistema de recomendación de productos y quiere que se actualice apenas un cliente hace clic en algo. Otro construye un modelo que predice el precio de una casa a partir de datos que se publican una vez al mes. ¿Cuál de los dos proyectos se beneficia de procesar los datos en tiempo real, y cuál no gana nada haciéndolo?

El de recomendaciones se beneficia del tiempo real: la recomendación pierde valor si llega horas después del clic. El de precios de casas no gana nada: los datos se publican una vez al mes, así que un batch mensual basta.

## Ejercicio 1: producir y consumir pedidos

Archivos: [`starter/ejercicio1_productor.py`](./starter/ejercicio1_productor.py), que arma 10 pedidos, y [`starter/ejercicio1_consumidor.py`](./starter/ejercicio1_consumidor.py), que los lee del tópico `pedidos` y los cuenta por categoría. Los dos ya corren contra Redpanda, pero tienen 4 `TODO` entre los dos. Córrelos en orden antes de tocar nada:

```
cd laboratorios/semana-06-sesion-02/starter
python3 ejercicio1_productor.py
python3 ejercicio1_consumidor.py
```

**Respuesta 1 (TODO 1), antes de ver la solución:** el productor imprimió los 10 eventos y el consumidor no recibió ninguno. ¿Qué le falta al productor?

Le falta publicar: el productor arma e imprime el evento, pero nunca llama a `productor.send("pedidos", evento)`.

**Respuesta 2 (TODO 2):** con el TODO 1 resuelto, el consumidor sigue sin recibir nada si lo corres después del productor, pero sí los recibe si ya estaba corriendo cuando el productor publicó. ¿Por qué?

Porque por defecto el consumidor empieza a leer desde el final del tópico (`auto_offset_reset="latest"`): solo ve lo que llega después de conectarse. Con `auto_offset_reset="earliest"` lee desde el primer evento guardado.

**Respuesta 3 (TODO 3):** ahora el consumidor imprime `b'{"id_pedido": 1, ...}'`. ¿Qué dos pasos de `serializar_evento` tiene que deshacer `deserializar_evento`, y en qué orden?

`serializar_evento` primero convierte el diccionario a texto JSON (`json.dumps`) y después a bytes (`.encode("utf-8")`). `deserializar_evento` los deshace en orden inverso: `datos.decode("utf-8")` y después `json.loads`.

**Respuesta 4 (TODO 4):** si corres el consumidor una segunda vez, ¿vuelve a mostrar los 10 eventos? Y si corres el productor otra vez, ¿el tópico queda con 10 o con 20?

Sí, vuelve a mostrar los 10: el tópico guarda los mensajes y, sin un grupo de consumidores que registre el offset, cada corrida lee desde el inicio. Si corro el productor otra vez, el tópico queda con 20: Kafka agrega eventos, no los reemplaza.

**Lo que confirmó la salida, TODO por TODO:**

Resumen final: {'hogar': 4, 'ropa': 3, 'electronica': 3}. Con el productor corrido dos veces, cada conteo se duplica. (Probado con un broker simulado en memoria, porque no tenía Docker para levantar Redpanda; falta correrlo contra Redpanda en el Codespace.)

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin registro: esta sesión fue antes de que el curso usara este repositorio, y no guardé mi voto.

**Tu razonamiento:**

Sin registro (ver arriba).

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Sin registro (ver arriba).

## Ejercicio 2: alertas de temperatura

Solo o en pareja. Archivos: [`starter/ejercicio2_productor.py`](./starter/ejercicio2_productor.py), que arma 8 lecturas de tres sensores, y [`starter/ejercicio2_consumidor.py`](./starter/ejercicio2_consumidor.py), que las lee del tópico `lecturas`. Son los mismos cuatro pasos del Ejercicio 1, más uno nuevo (TODO 5): una alerta cuando la temperatura pasa de 30 grados. Al final, el consumidor imprime una comprobación por TODO: complétalos hasta que todas digan `OK`.

```
python3 ejercicio2_productor.py
python3 ejercicio2_consumidor.py
```

**Respuesta 1:** ¿cuántas alertas aparecieron, de qué sensor, y en qué momento las imprimió el consumidor: al final, o a medida que llegaba cada lectura?

2 alertas, las dos del sensor `techo` (31.5 y 33.0 grados). Se imprimieron a medida que llegaba cada lectura, no al final.

**Respuesta 2:** si el productor corriera todo el día enviando una lectura por minuto, ¿en qué cambiaría tu consumidor? ¿Seguiría teniendo sentido `consumer_timeout_ms`?

Sería un proceso que corre indefinidamente. `consumer_timeout_ms` ya no tendría sentido, porque haría que el consumidor se detenga después de 10 segundos sin lecturas. Además tendría que manejar un `group_id` para retomar donde quedó si se reinicia.

**Si terminas antes:** abre dos terminales y corre el consumidor del Ejercicio 2 en las dos al mismo tiempo, y después el productor. ¿Las dos reciben las 8 lecturas, o se las reparten? Compáralo con tu voto del ConcepTest.

Las dos reciben las 8 lecturas: sin `group_id`, cada consumidor es independiente y lee todo el tópico. Para que se las repartan tendrían que compartir un `group_id` y el tópico tener varias particiones. No hice esta prueba con dos terminales; lo respondo por cómo funciona Kafka.

## Ejercicio 3: tu propio proyecto, ¿streaming o batch?

Aplica las dos preguntas que decidieron el caso de apertura a tu propio proyecto, y produce/consume al menos un evento representativo de tu proyecto con Redpanda. Parte de la plantilla [`plantilla-kafka/`](./plantilla-kafka/), que trae los `TODO` marcados en `productor.py` y `consumidor.py` en vez del código en blanco: copia los dos archivos a `psets/proyecto/procesamiento/` y complétalos ahí.

### Paso 1: responde las dos preguntas de decisión para tu proyecto (5 minutos)

¿La decisión que tu proyecto habilita pierde valor si se toma con datos de hace una hora, un día o una semana? ¿Los datos de tu proyecto llegan de forma continua e impredecible, o en bloques ya definidos?

La decisión de GrantMatch (recomendar awards a un investigador) no pierde valor si se toma con datos de hace un día: una convocatoria dura semanas o meses. Los datos llegan en bloques (OpenAlex se actualiza periódicamente y la verdad tarda meses). Conclusión: batch, con un lote nocturno, como quedó en el PSet 4.

### Paso 2: escribe tu productor (7 minutos)

Reemplaza el tópico y los eventos de ejemplo por al menos un evento representativo de tu propio proyecto.

Tópico `awards_nuevos`, con 5 awards de ejemplo (`award_key`, `funder_country_code`, `award_field_name`, `amount_usd`, `award_start_year`), en `psets/proyecto/procesamiento/productor.py`.

### Paso 3: escribe tu consumidor y confirma que recibe lo publicado (8 minutos)

El consumidor (`psets/proyecto/procesamiento/consumidor.py`) recibió los 5 awards y los contó por país del financiador: {'US': 2, 'CN': 1, 'GB': 1, 'EC': 1}. (Probado con un broker simulado en memoria, porque no tenía Docker para levantar Redpanda; falta correrlo contra Redpanda en el Codespace.)

## Al terminar

Apaga Redpanda desde `starter/`:

```
docker compose down
```

Este broker no tiene volumen: al apagarlo se pierden los tópicos y los mensajes que produjiste. Para el laboratorio integrador de la Semana 7 no los necesitas; si tu proyecto usa streaming, lo vuelves a levantar con `docker compose up -d` y tu productor genera los eventos otra vez.

## Antes de la próxima sesión

Ya decidiste si tu proyecto necesita streaming, y produjiste/consumiste tu primer flujo de eventos.

Pregunta: llevas cuatro semanas construyendo piezas sueltas del pipeline de tu proyecto (contenedor, infraestructura, orquestación, calidad, warehouse, modelado, batch, streaming). ¿Qué falta para que todas esas piezas corran juntas, de principio a fin, sin que tengas que ejecutarlas una por una a mano?

Un orquestador que encadene todas las piezas en un solo flujo con dependencias (ingesta, calidad, warehouse y dbt, procesamiento), programado y con reintentos, para que una corrida vaya de punta a punta sola. Es lo que hace el laboratorio integrador con Kestra.

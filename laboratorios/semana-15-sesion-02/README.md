# Semana 15, Sesión 2: Laboratorio Integrador II

> Objetivo: aplicar de forma integrada los temas de modelado, despliegue, monitoreo y comunicación del curso.

**Sin lectura nueva.**

## El caso

Dos hoteles en Portugal, uno de ciudad y uno de playa. Cada lunes, el área de ingresos decide qué habitaciones de las llegadas de esa semana vuelve a vender, apostando a que esas reservas se van a cancelar. Las dos formas de equivocarse no cuestan lo mismo:

| Error | Qué pasa | Costo |
|---|---|---|
| Se sobrevende y el huésped llega | Hay que alojarlo en otro hotel | 200 euros |
| No se sobrevende y la reserva se cancela | La habitación queda vacía | 100 euros |

Tu trabajo: un modelo que estime la probabilidad de cancelación de cada reserva, puesto a correr cada lunes, vigilado mes a mes y explicado al stakeholder del negocio.

## Los datos

[`starter/reservas_hotel.parquet`](./starter/reservas_hotel.parquet): 119 208 reservas con llegada entre el 1 de julio de 2015 y el 31 de agosto de 2017, de [Hotel booking demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) (Kaggle). Las publicaron Nuno Antonio, Ana de Almeida y Luís Nunes en [*Data in Brief*, 22 (2019), 41-49](https://doi.org/10.1016/j.dib.2018.11.126), con licencia CC BY 4.0. La descripción de cada columna está en la página de Kaggle; el objetivo es `is_canceled`.

El archivo ya está limpio: la fecha de llegada viene armada en `arrival_date`, el texto `"NULL"` de `country`, `agent` y `company` es un nulo, y se quitaron 180 reservas sin huéspedes y 2 con una tarifa imposible. Las filas idénticas se conservan: el dataset no trae identificador (`id_reserva` es el número de fila del original), y los autores dicen que cada fila es una reserva.

## Cómo se trabaja

Todo corre desde la carpeta `starter/`, con MLflow en el puerto 5050:

```
cd laboratorios/semana-15-sesion-02/starter
```

Son seis etapas. En cada una completas los `TODO` del archivo que dice la tabla, corres el script y después `python comprobar.py`. Pasas a la siguiente etapa cuando la tuya dice `OK`: cada script lee lo que dejó el anterior. Los scripts corren sin resolver; la salida de la primera corrida es parte del laboratorio.

| Etapa | Integra | Archivos | `TODO` |
|---|---|---|---|
| 1. El warehouse | Semanas 5 y 11 | `cargar.py` | 1 y 2 |
| 2. Entrenar y elegir | Semanas 9 a 11 | `entrenar.py`, `hotel.py` | 3 a 5 |
| 3. Registrar | Semanas 11 y 13 | `registrar.py` | 6 y 7 |
| 4. Puntuar la semana | Semana 12 | `puntuar_semana.py`, `test_puntuar_semana.py` | 8 a 10 |
| 5. Monitorear y decidir | Semanas 13 a 15 | `monitorear.py` | 11, y dos pasos sin `TODO` |
| 6. Comunicar | Semana 14 | este README | |

`hotel.py` es lo que comparten todas las etapas: las columnas del modelo, la preparación, los costos y `leer(periodo)`, que trae un período desde DuckDB.

## Etapa 1: el warehouse

`cargar.py` crea `hotel.duckdb` con la tabla `reservas` y la vista `reservas_modelo`, que agrega el período de cada reserva: entrenamiento hasta 2016, validación de enero a abril de 2017 y producción de mayo a agosto de 2017. El período de producción hace de "el futuro": el modelo no lo ve hasta la Etapa 5.

```
python cargar.py
```

- [x] Corrí `cargar.py` sin resolver y leí el período provisional.
- [x] TODO 1: el período sale de `arrival_date`.
- [x] TODO 2: el resumen por período muestra reservas, tasa de cancelación y fechas.
- [x] `comprobar.py` dice `Etapa 1: OK`.

**Respuesta 1 (TODO 1 y 2):** con el período provisional, ¿desde qué fecha empezaba la validación? Si el modelo se usa por primera vez en enero de 2017, ¿qué sabría al entrenar que ese día todavía no existe?

Con el período provisional, la validación empezaba el **1 de julio de 2015**, el mismo día que el entrenamiento: era una de cada cinco reservas (`id_reserva % 5 = 0`) sacada de todo el histórico hasta abril de 2017. El entrenamiento también tenía reservas de enero a abril de 2017. Si el modelo se usa por primera vez en enero de 2017, al entrenar habría visto llegadas y cancelaciones de enero a abril de 2017 que ese día todavía no ocurrieron: la temporada de esos meses, los precios (`adr`) y la tasa de cancelación del año nuevo. Con el corte por fecha queda así:
- entrenamiento: 78 589 reservas (2015-07-01 a 2016-12-31), con 36.2 % de cancelación;
- validación: 18 442 reservas (2017-01-01 a 2017-04-30), con 36.5 %;
- producción: 22 177 reservas (2017-05-01 a 2017-08-31), con 40.6 %.

## Etapa 2: entrenar y elegir

`entrenar.py` entrena una regresión logística (la línea base) y un bosque aleatorio, elige el umbral de cada uno por costo en validación y deja las dos corridas en el experimento `cancelaciones-hotel` de MLflow.

```
python entrenar.py
```

- [x] TODO 3: `mejor_umbral` devuelve el umbral de menor costo.
- [x] TODO 4: cada corrida guarda sus métricas y el pipeline como artefacto `modelo`.
- [x] Corrí `entrenar.py` y leí el costo de los dos modelos.
- [x] TODO 5 (`hotel.py`): quité la columna que no se conoce al puntuar, y volví a correr `entrenar.py`.
- [x] `comprobar.py` dice `Etapa 2: OK`.

**Respuesta 2 (antes del TODO 5):** costo 0 y recall 1.0 en los dos modelos. ¿Qué columna lo explica? ¿Qué día se conoce su valor?

Lo explica **`reservation_status`** (`Canceled`, `Check-Out` o `No-Show`): es el objetivo escrito de otra forma. Su valor se conoce recién el día de la llegada o después: cuando el huésped hizo check-out, no se presentó, o cuando la reserva ya se canceló (`reservation_status_date`). El lunes en que se decide qué sobrevender todavía no existe. Por eso los dos modelos daban costo 0 y recall 1.0, con umbrales absurdos (0.05 la logística y 0.25 el bosque): no predecían, leían la respuesta.

**Respuesta 3 (después del TODO 5):** ¿qué modelo gana, con qué umbral y qué costo? ¿Cuánto ahorra, en euros y en porcentaje, frente a no sobrevender nunca?

Gana el **bosque aleatorio**, con umbral **0.5**: costo de 421 900 € en validación, recall 0.581 y precisión 0.849. La logística queda en 444 600 € (umbral 0.55, recall 0.496). No sobrevender nunca cuesta 673 600 €. El bosque ahorra **251 700 €, un 37.4 %**.

## Etapa 3: registrar

`registrar.py` toma la corrida más barata de la última ejecución de `entrenar.py`, la registra como una versión nueva de `cancelaciones-hotel` con su umbral como etiqueta y le pone el alias `produccion`.

```
python registrar.py
```

- [x] TODO 6: las corridas quedan ordenadas por `metrics.costo_validacion`.
- [x] TODO 7: la versión nueva tiene el alias `produccion`.
- [ ] Vi la versión, su etiqueta `umbral` y su corrida en la pestaña **Models** de MLflow.
- [x] `comprobar.py` dice `Etapa 3: OK`.

**Respuesta 4:** en MLflow, el experimento tiene también las corridas con costo 0. ¿Por qué `registrar.py` no eligió una de ellas? Si alguien pregunta dentro de un mes con qué columnas se entrenó el modelo de `produccion`, ¿dónde lo ves?

`registrar.py` solo elige entre las corridas de la **última ejecución** (`params.ejecucion`, la fecha y hora en que corrió `entrenar.py`). Las corridas con costo 0 son de una ejecución anterior, la que todavía tenía `reservation_status`, así que ni siquiera compiten. Además, con el orden por `metrics.costo_validacion` ganarían ellas si se mezclaran: por eso filtrar por ejecución es parte del criterio.

Las columnas con que se entrenó el modelo de `produccion` se ven en MLflow: en la pestaña **Models** se abre la versión con alias `produccion` y se sigue el enlace a su corrida (`run_id`). Ahí están:
- el parámetro `columnas`, con la lista exacta;
- la firma del artefacto `modelo`;
- el parámetro `umbral`, que también viaja como etiqueta de la versión.

## Etapa 4: puntuar la semana

`puntuar_semana.py` carga la versión `produccion` y su umbral desde el registro, trae de DuckDB las llegadas de la semana y escribe `semana_<lunes>.csv`, con la versión que puntuó cada reserva.

```
python puntuar_semana.py 2017-08-07
pytest -v
```

- [x] TODO 8: la consulta trae las llegadas del lunes al domingo.
- [x] TODO 9: `puntuar` devuelve las cinco columnas del docstring.
- [x] TODO 10: `test_sobrevender_sigue_al_umbral` tiene sus `assert`, y `pytest -v` pasa.
- [x] `comprobar.py` dice `Etapa 4: OK`.

**Respuesta 5:** ¿cuántas llegadas tiene la semana del 7 de agosto y cuántas se sobrevenden? Esta decisión se toma en lote, el lunes. ¿Qué tendría que pasar en el hotel para que hiciera falta puntuar cada reserva en línea, al momento de hacerla?

La semana del 7 de agosto tiene **1089 llegadas**, y se sobrevenden **236**, con el umbral 0.5 y la versión que tiene el alias `produccion` (en mi corrida, la 1; si `registrar.py` ya había corrido antes, el número es otro).

El lote alcanza porque la decisión se toma una vez por semana, el lunes, para llegadas ya conocidas. Haría falta puntuar en línea si el hotel tuviera que decidir al momento de cada reserva. Por ejemplo: si ofreciera la habitación sobrevendida a otro cliente en el mismo minuto, si fijara el precio o el depósito según el riesgo de cancelación mientras el cliente reserva, o si la mayoría de las reservas llegaran con muy poca anticipación (lead time de horas) y un lote semanal ya no alcanzara a usarlas.

**Respuesta 6 (TODO 10):** antes de escribir los `assert`, ¿qué decía `pytest` de `test_sobrevender_sigue_al_umbral`? ¿Por qué eso no prueba nada?

Antes de los `assert`, `pytest` decía **PASSED**. No prueba nada: una prueba sin `assert` solo comprueba que la función no lance una excepción. Pasaría igual si `sobrevender` fuera siempre `False`, como en el código inicial, o si el umbral se aplicara al revés. Ahora comprueba que con probabilidad 0.333 el umbral 0.3 sobrevende las tres reservas y el 0.4 ninguna.

## Etapa 5: monitorear y decidir

`monitorear.py` puntúa las reservas de mayo a agosto de 2017 con la versión `produccion` y arma, mes por mes, el recall, el costo con y sin modelo, el PSI de `lead_time` contra el entrenamiento y una decisión. Después, la tasa de reubicación de los huéspedes de Portugal y del resto. El criterio está en las constantes del principio del archivo.

```
python monitorear.py
```

- [x] TODO 11: `psi`, la misma función de la Semana 14, Sesión 1.
- [x] `con_decision`, sin `TODO`: sigue el docstring.
- [x] `reubicados_por_grupo`, sin `TODO`: sigue el docstring.
- [x] `comprobar.py` dice `Etapa 5: OK`.

**Respuesta 7:** ¿qué meses dicen `ajustar`, y por cuál de las dos condiciones cada uno? ¿Algún mes dice `retirar`? ¿Qué significa eso en euros?

**Julio y agosto** dicen `ajustar`. Mayo y junio dicen `mantener`. Ningún mes dice `retirar`.

| Mes | Recall | PSI de `lead_time` | Decisión | Costo con modelo | Costo sin modelo |
|---|---|---|---|---|---|
| Mayo | 0.586 | 0.162 | mantener | 159 300 € | 276 200 € |
| Junio | 0.595 | 0.234 | mantener | 151 400 € | 243 800 € |
| Julio | 0.473 | 0.308 | ajustar | 167 800 € | 198 400 € |
| Agosto | 0.436 | 0.227 | ajustar | 147 200 € | 181 400 € |

**Por qué cada mes de `ajustar`:**
- **Julio**, por las dos condiciones: el recall (0.473) cae por debajo de 0.85 × 0.581 = 0.494, y el PSI (0.308) supera 0.25.
- **Agosto**, solo por el recall (0.436). Su PSI (0.227) queda bajo 0.25.

**En euros.** Que ningún mes diga `retirar` significa que el modelo siempre costó menos que no sobrevender. En los cuatro meses costó 625 700 € contra 899 800 € sin modelo: un ahorro de 274 100 € (30.5 %). El intervalo de 95 % por bootstrap de reservas va de 255 600 a 292 900 €. El ahorro mensual se achica en verano: 116 900 € en mayo, 30 600 € en julio y 34 200 € en agosto.

**Ojo: el `ajustar` de julio y agosto es en parte una falsa alarma del criterio.** El recall de referencia es el de validación (enero a abril), invierno. Hice la misma prueba un año antes: entrené hasta abril de 2016 y evalué cada mes siguiente. Ese verano el recall también se desplomó: 0.68 en mayo, 0.60 en junio, 0.34 en julio y 0.26 en agosto. En verano el modelo siempre detecta menos cancelaciones, y no es algo que haya pasado en 2017. Comparar julio contra invierno marca `ajustar` todos los veranos.

_(Los números adicionales de las respuestas 7 a 9 y de la Etapa 6 se reproducen con `python analisis_extra.py` en `starter/`.)_

**Respuesta 8:** el PSI compara cada mes contra todo el entrenamiento, que incluye eneros y febreros. ¿El PSI de julio mide deriva, o mide el verano? ¿Contra qué referencia compararías julio de 2017?

Mide **sobre todo el verano**. El entrenamiento mezcla todos los meses, incluidos eneros y febreros con lead times cortos. En verano se reserva con mucha más anticipación (vacaciones, grupos), así que julio sale "derivado" aunque se parezca a julio de 2016.

Compararía julio de 2017 contra **julio de 2016**, el mismo momento del año. Lo calculé con los mismos cortes por cuantiles:

| Mes de 2017 | PSI contra todo el entrenamiento | PSI contra el mismo mes de 2016 |
|---|---|---|
| Mayo | 0.162 | 0.060 |
| Junio | 0.234 | 0.093 |
| Julio | 0.308 | 0.106 |
| Agosto | 0.227 | 0.033 |

Contra el mismo mes del año anterior, ningún mes pasa de 0.25, y julio queda apenas en aviso. Los clientes de 2017 reservan casi igual que los de 2016: lo que marcaba el PSI era el verano, no una deriva.

**Respuesta 9:** ¿qué meses salen para revisar? De cada 100 huéspedes de Portugal que llegaron en julio, ¿a cuántos se reubicó? ¿Y del resto? `country` es una columna del modelo: ¿la dejarías? ¿Qué necesitas saber para decidirlo, y quién decide?

Salen para revisar **julio y agosto**. En **julio**, de cada 100 huéspedes de Portugal que llegaron, el modelo reubicó a **12.6**; del resto, a **8.8**. Es 1.43 veces más, sobre 578 y 2748 llegadas. En agosto: 9.6 contra 6.5. En mayo y junio Portugal estaba por debajo del resto (4.4 contra 6.7, y 4.9 contra 9.0).

**¿Dejaría `country`?** Para decidirlo hice lo primero que hay que saber: entrené el mismo bosque sin `country` y elegí su umbral por costo en validación.

| | Con `country` | Sin `country` |
|---|---|---|
| Umbral | 0.50 | 0.55 |
| Costo en validación | 421 900 € | 436 300 € (+3.4 %) |
| Costo de mayo a agosto 2017 | 625 700 € | 646 100 € (+20 400 €) |
| Reubicados de Portugal en julio (por cada 100 que llegaron) | 12.6 | 2.2 |
| Reubicados del resto en julio (por cada 100 que llegaron) | 8.8 | 8.9 |

La disparidad la produce `country`: sin esa columna, los huéspedes portugueses dejan de ser reubicados de más, y el resto queda igual. Quitarla cuesta unos 20 000 € en cuatro meses, un 3 % más.

**Mi recomendación es quitarla.** Reubicar a un huésped por su nacionalidad es un trato desigual que el huésped no puede ver ni reclamar. Por 3 % del costo no vale el riesgo legal y de reputación.

**Quién decide.** No el equipo de datos solo. Decide la **gerencia de ingresos**, que asume el costo, con **legal o cumplimiento**, porque el riesgo es de trato discriminatorio. Necesitan esta tabla, y saber si las reservas portuguesas cancelan más por algo que sí se puede usar (canal, grupos, anticipación) o solo por el país.

## Etapa 6: comunicar

Con los números de `monitoreo.csv` y `reubicados.csv`, escribe lo que le dirías el 1 de septiembre de 2017 a la gerencia del hotel, que decide si el modelo sigue.

**El título (la conclusión, en una oración):**

El modelo de sobreventa ahorró **unos 274 000 € de mayo a agosto** (30 % menos que no sobrevender) y puede seguir, con dos cambios: quitar el país del huésped y vigilar cada mes contra el mismo mes del año anterior.

**El número que la sostiene, en euros, con su supuesto:**

Con el modelo, los errores costaron **625 700 €** en los cuatro meses; sin sobrevender habrían costado **899 800 €**. El ahorro es de **274 100 €**, con un intervalo de 95 % de 255 600 a 292 900 €.

El supuesto: cada huésped reubicado cuesta 200 € y cada habitación cancelada y no vendida, 100 €. Hubo 1 028 reubicaciones. Si una reubicación costara 300 €, el ahorro bajaría a 171 300 €; con 400 €, a 68 500 €. Antes de escalar, conviene medir cuánto cuesta de verdad una reubicación, incluida la reseña del huésped.

**La limitación que tienen que conocer:**

En julio y agosto el modelo detecta menos cancelaciones (47 % y 44 %, frente al 58 % de la validación) y el ahorro se achica a unos 30 000 € al mes. No es que el modelo se haya roto: el verano de 2016 mostró la misma caída. Es estacional. Pero significa que en temporada alta el modelo ahorra menos, justo cuando más ocupado está el hotel.

Además, el modelo usa el país del huésped: en julio reubicó a 12.6 de cada 100 huéspedes portugueses y a 8.8 del resto. Sin esa variable, la diferencia desaparece (2.2 contra 8.9) y el costo sube solo 3 %.

**El pedido (qué decisión necesitas de ellos):**

Necesito tres decisiones:
1. **Aprobar que se quite el país del huésped** del modelo, junto con legal: cuesta unos 20 000 € cada cuatro meses y elimina el trato desigual.
2. **Aprobar el reentrenamiento** con las reservas hasta agosto de 2017. Para probarlo antes de usarlo: entrenar hasta junio de 2017 y medirlo en julio y agosto de 2017, que no habrá visto; si ahorra al menos lo mismo, se reentrena con todo hasta agosto y pasa a producción.
3. **Aprobar que la vigilancia mensual compare** cada mes con el mismo mes del año anterior, para que no pida ajustes todos los veranos.

## Checklist final

- [x] `python comprobar.py` dice `OK` en las cinco etapas.
- [x] `pytest -v` pasa.
- [x] Las nueve respuestas y la Etapa 6 están escritas, con sus números.
- [x] Hiciste commit y push de `starter/` y de este README a tu fork (`hotel.duckdb` y el registro de MLflow no se suben).

**Si terminas antes:** agrega `assigned_room_type` a `CATEGORICAS`, vuelve a correr `entrenar.py` y compara el costo. ¿Cuándo se conoce el tipo de habitación asignada? ¿La usarías para puntuar la semana?

Con `assigned_room_type` el bosque baja a 419 200 € (umbral 0.45, recall 0.612), frente a 421 900 € sin ella: mejora apenas 2 700 €. Pero el tipo de habitación asignada se conoce recién en el check-in, o cerca de la llegada, cuando el hotel reasigna: el lunes en que se puntúa la semana, la mayoría de las reservas todavía no lo tienen. Además se filtra el objetivo: cuando la habitación asignada difiere de la reservada, en el entrenamiento solo cancela el 4.7 %, contra el 41.6 % cuando coinciden, porque las reasignaciones se registran sobre todo en huéspedes que sí llegaron. **No la usaría para puntuar la semana.**

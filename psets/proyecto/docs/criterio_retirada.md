# Criterio de retirada del modelo de GrantMatch

Este criterio dice cuándo el modelo en producción (`grantmatch@produccion`, gradient boosting, umbral 0.10) se **revisa**, se **ajusta** (reentrenar y comparar) o se **retira** (se apaga y entra el respaldo). Cada número está fijado antes de mirar los datos de producción. Las métricas son las que ya registra el monitoreo ([`monitoreo.md`](monitoreo.md)): las de `/metricas` y `/deriva` del servicio y las de `monitoreo/desempeno.py`.

## Qué reemplaza al modelo si se apaga

**El respaldo es una regla:** recomendar el award si el país del financiador está entre los de los autores (`funder_en_pais_autor` = 1) o si el award y la publicación son del mismo campo (`mismo_campo` = 1). No uso la línea base del PSet 3 (`DummyClassifier`, AUC 0.5) porque no ordena nada y recomendaría todo o nada.

En `pares_proyecto.csv`, con los pares desde 2020:

| | Modelo (umbral 0.10) | Regla de respaldo |
|---|---|---|
| Recall | 0.982 (validación por award) | 0.86 |
| Recomendaciones de más (falsos positivos) | Las del modelo | 19 % de los pares no pertinentes |

**Qué pierde el investigador mientras tanto:** unos 12 de cada 100 awards que sí eran para él, y una lista más ruidosa. Pierde sobre todo los awards de financiadores extranjeros de otro campo, porque la regla solo mira país y campo.

La regla corre sin el modelo, en el mismo lote nocturno. El servicio la activa con una variable de entorno y responde `version_modelo = "regla"`, así que cada recomendación dice de dónde salió.

## Las condiciones

Los **períodos son semanas**: el lote nocturno de una semana, unos 500 pares por noche. Las métricas de desempeño solo se juzgan en **semanas maduras**, es decir, 365 días después de su último día. Antes de eso, un par sin confirmar todavía puede aparecer en OpenAlex.

| # | Condición | Métrica (fuente) | Umbral | Períodos seguidos | Respuesta | Riesgo que la justifica |
|---|---|---|---|---|---|---|
| 1 | Deriva de datos | PSI de `funder_en_pais_autor`, `funder_country_code` y `cited_by_count` (`/deriva`) | > 0.10 en cualquiera, con la ventana llena (500 pares) | 1 | **Revisar** | Operativo. En 200 ventanas normales el PSI máximo fue 0.055, así que una sola ventana sobre 0.10 ya es señal. Pero la deriva de datos casi no dañó al modelo en la simulación (China ×8: AUC 0.90 → 0.89), así que no alcanza para reentrenar |
| 2 | Las predicciones cambian | Tasa de recomendación (registro de predicciones) | Fuera de ±25 % de la de validación | 2 | **Revisar** | Operativo. Es la única señal del mismo día que dice algo del modelo y no solo de la entrada. Pido dos semanas porque la tasa depende de qué convocatorias entraron esa semana |
| 3 | Sistema | Errores ≥ 500, o p95 de latencia (`/metricas`) | Cualquier 5xx, o p95 > 100 ms | 1 noche | **Revisar** el servicio, sin tocar el modelo | Operativo. Si el lote no corre, nadie recibe recomendaciones |
| 4 | Desempeño bajo | Recall al umbral 0.10 (`desempeno.py`) | < 0.90 | 1 semana madura | **Ajustar**: reentrenar con datos recientes y comparar contra producción | Operativo. El falso negativo es el error caro (10 a 1): un award perdido puede ser un financiamiento de cientos de miles de dólares |
| 5 | Desempeño peor que el respaldo | Recall al umbral 0.10 (`desempeno.py`) | < 0.86, el recall de la regla de respaldo | 2 semanas maduras | **Retirar** | Operativo. Si el modelo pierde más awards pertinentes que la regla, no aporta. Pido dos semanas para no apagarlo por una semana rara: cada semana madura tiene unos 3 500 pares |
| 6 | El modelo ya no ordena | AUC (`desempeno.py`) | < 0.85, contra 0.897 ± 0.005 en validación | 2 semanas maduras | **Retirar** | Operativo. La deriva conceptual simulada (financiamiento internacional) la bajó a 0.46 sin mover el PSI |
| 7 | **Por grupo:** investigadores fuera del país del financiador | Recall al umbral 0.10, solo en pares con `funder_en_pais_autor` = 0 (`desempeno.py`) | Más de 2 errores estándar por debajo del recall de los pares con `funder_en_pais_autor` = 1 | 2 períodos de 4 semanas maduras | **Ajustar**, y **retirar** si el ajuste no cierra la brecha en el período siguiente | Ético (ver abajo) |

**Mínimo de casos para juzgar el grupo (condición 7).** Se necesitan al menos **100 pares pertinentes** del grupo. Con recall cerca de 0.9, el error estándar es √(0.9·0.1/100) ≈ 0.03, y con menos casos una brecha de 5 puntos no se distingue del ruido.

En los datos, los pares con `funder_en_pais_autor` = 0 son la mitad de los pares, pero solo el 16 % de los pertinentes (356 de 2 278 en prueba). En un lote de 500 pares por noche llegan unos 40 pertinentes del grupo por semana. Por eso el período es de **4 semanas maduras** y no de una.

## El grupo donde el error cae sobre alguien distinto

Los investigadores que no comparten país con el financiador, sobre todo los de países del Sur Global, que dependen más de fondos internacionales.

**La feature que más pesa favorece a los pares nacionales:** `funder_en_pais_autor` tiene 0.79 de la importancia. Si un financiador abre convocatorias internacionales, el modelo tiende a no recomendárselas al investigador extranjero, y el falso negativo cae sobre él.

**No puede reclamar:** nadie ve la recomendación que no llegó. Un falso positivo sí se ve: el investigador lo lee y lo descarta. Por eso la condición se juzga con el recall y no con la precisión.

**El total no lo muestra:** el grupo es solo el 16 % de los pertinentes. Una caída fuerte en él apenas mueve el recall total. Una brecha significativa contra este grupo es inaceptable para las personas, aunque el costo total la tolere, y por eso puede llevar a retirar el modelo.

`is_global_south` no sirve para definir el grupo: describe al **financiador**, no al investigador.

## Quién decide y quién se entera

| Respuesta | Quién decide | Quién se entera |
|---|---|---|
| Revisar (1, 2, 3) | Quien mantiene el modelo, al día siguiente de la alerta | El equipo de datos, si la causa está en la OBT o en la ingesta |
| Ajustar (4, 7) | Quien mantiene el modelo, que reentrena y compara | El equipo. Si se ajusta por el grupo de la condición 7, también el responsable de producto |
| Retirar (5, 6, 7) | El responsable de producto, con la evidencia de quien mantiene el modelo. Apagar cambia lo que reciben los usuarios, así que no lo decide solo el equipo técnico | Los investigadores: un aviso en la lista de que las recomendaciones pasan a ser por regla. También el equipo de datos y el de soporte |

Cada retiro queda documentado con la condición que se cumplió, las métricas de las semanas que la cumplieron y la versión que se retiró. Se usa la etiqueta `retirada_por` en el registro de MLflow, igual que `promovida_por`. El registro de predicciones se conserva como evidencia.

**Qué tiene que cumplir una versión nueva para volver a producción.** Los tres requisitos de [`despliegue.md`](despliegue.md#versionado-y-registro) y dos más:
- mayor AUC de prueba que la versión retirada, con la misma división y la misma huella de datos;
- `pytest psets/proyecto` en verde;
- sin perder recall al umbral 0.10 en la validación por award;
- recall ≥ 0.86 (el de la regla de respaldo) en las semanas maduras que hicieron saltar el retiro, puntuadas de nuevo;
- en el grupo de la condición 7, brecha de recall no mayor a 2 errores estándar.

## Lo que este criterio no ve

**La deriva conceptual del último año.** Las condiciones que juzgan si el modelo acierta (4 a 7) esperan 365 días. Si mañana los financiadores empiezan a financiar a autores de otros países, el PSI no se mueve, porque los pares que llegan son los mismos. En la simulación, con 50 % de financiamiento internacional la AUC cayó a 0.46 y ninguna alerta del mismo día se encendió. Durante un año el modelo puede ser peor que el azar sin que se cumpla ninguna condición.

La única señal posible sería la condición 2, si el cambio mueve la tasa de recomendación más de 25 %, y en la simulación no la movió.

**Lo que se puede hacer:** confirmar a mano una muestra pequeña de pares recientes, por ejemplo preguntando a los investigadores si el award era para ellos, para tener un recall aproximado antes del año. Hoy no está implementado.

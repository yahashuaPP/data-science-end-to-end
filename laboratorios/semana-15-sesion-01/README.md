# Semana 15, Sesión 1: Ética operativa y criterios de retirada de modelos

> Objetivo de la sesión: argumentar bajo qué criterios operativos y éticos el modelo de tu proyecto, u otro caso real discutido en clase, debería ajustarse o retirarse de producción.

**Lectura previa de esta sesión:** ["AI Model Lifecycle Management: From Development to Decommissioning"](https://blog.cognitiveview.com/ai-model-lifecycle-management-from-development-to-decommissioning/), CognitiveView.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 11: The Human Side of Machine Learning.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Los dos ejercicios usan los datos de noviembre de la Semana 13: los viajes con la tarifa estimada y la cobrada, y los pagos con sus contracargos.

## Antes de empezar

A partir de la lectura previa:

**¿En qué fases divide el artículo la vida de un modelo? ¿Qué dice sobre cuándo hay que retirarlo y qué hay que hacer al retirarlo?**

Lo divide en cinco fases: desarrollo y entrenamiento, evaluación y pruebas, despliegue y monitoreo, mantenimiento y mejora continua, y retiro. Sobre el retiro dice que el modelo se saca cuando queda obsoleto o deja de cumplir una norma, y que retirarlo es un paso gobernado: documentar por qué sale de servicio, aplicar las políticas de retención y borrado de datos (GDPR, CCPA y las del sector) y guardar los registros que muestran que el retiro cumplió con la gobernanza.

**El artículo dice que un modelo se retira cuando queda obsoleto o deja de cumplir una norma. ¿Alcanza eso para decidir, un lunes cualquiera, si el modelo de tu proyecto se apaga?**

No. "Obsoleto" no dice cuánto tiene que empeorar ni durante cuánto tiempo, y "deja de cumplir una norma" solo cubre el riesgo legal. Un lunes necesito números escritos antes de mirar los datos: qué métrica, qué umbral, cuántos períodos seguidos y quién decide. En GrantMatch además la verdad tarda un año en llegar, así que el lunes solo veo métricas indirectas; el criterio tiene que decir qué se puede decidir con ellas y qué hay que esperar.

## Pregunta de apertura

La sesión pasada te pregunté bajo qué condición apagarías el modelo de tu proyecto, y quién tendría que enterarse. Escribe tu respuesta de entonces, o la de hoy si cambió.

Apagaría el modelo de GrantMatch si el recall al umbral de 0.10 cae bajo 0.85 en dos semanas maduras seguidas, porque ahí la línea base (recomendar por coincidencia de campo) pierde menos awards pertinentes que el modelo. Se tendrían que enterar el equipo que mantiene el modelo, que decide, y los usuarios: los investigadores tienen que saber que sus recomendaciones pasan a ser por regla simple.

## Ejercicio 1: el criterio de la tarifa, en código

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`tarifas_noviembre.csv`](./starter/ejercicio1/tarifas_noviembre.csv) son los mismos 1156 viajes de la sesión pasada. [`criterio_retirada.py`](./starter/ejercicio1/criterio_retirada.py) aplica, semana por semana, un criterio escrito en las constantes del principio: cuándo se reentrena el modelo, cuándo se apaga y qué zonas hay que revisar. Los 4 `TODO`: el ajuste, el retiro, las zonas y la decisión.

```
python criterio_retirada.py
```

**Respuesta 1 (TODO 1 y 2):** el 47% de los pasajeros pagó más de 20% sobre lo estimado en la semana del 16 de noviembre. ¿Apagarías el modelo esa misma semana, o esperarías a la siguiente? ¿Qué pierdes en cada caso?

Esperaría a la siguiente. Con una sola semana sobre el umbral no distingo un problema persistente de una semana rara, y apagar tiene costo: pasa a la regla de antes y se pierde lo que el modelo sí acierta. Si espero, pierdo una semana más en que casi la mitad de los pasajeros (46%) paga más de 20% sobre lo estimado. Mientras espero, la decisión de esa semana es `ajustar`: se reentrena con datos recientes, así que no se deja de actuar.

**Respuesta 2 (TODO 3):** antes del aumento del 16 de noviembre, el modelo parecía funcionar: solo 4.4% de los pasajeros pagaba más de 20% sobre lo estimado. ¿Crees que eso vale igual para todas las zonas de origen? ¿Cuál esperas que esté peor, y por qué?

No. El 4.4% es un promedio y esconde zonas. Esperaba que estuviera peor una zona con tráfico o recorridos menos predecibles que el resto, y el script lo confirma: Harlem, con 39 viajes, tuvo 10.3% de pasajeros que pagaban más de 20% sobre lo estimado, más del doble del total. Ahí el modelo ya fallaba antes del aumento del 16 de noviembre, y el promedio no lo mostraba.

**Respuesta 3 (TODO 4):** la tabla final dice `ajustar` en la semana del 16 y `retirar` en la del 23. ¿Qué tiene que pasar el día que el script dice `retirar`? ¿Qué ve el pasajero en la app a partir de ese momento?

Ese día deja de servir el modelo y entra el respaldo definido de antemano: la tarifa fija o la regla de antes (distancia por tarifa base). Hay que documentar por qué se apagó, avisar a operaciones y al equipo de producto, y guardar las predicciones y métricas para la auditoría. El pasajero ya no ve una tarifa estimada del modelo: ve la estimación por la regla, o un rango en vez de un número, y no debería volver a pagar mucho más de lo que se le mostró.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

No estuve en esta parte de la clase y la pregunta del ConcepTest no está en el README, así que no tengo voto.

**Tu razonamiento:**

Sin la pregunta no puedo razonar el voto. Lo que sí aprendí en el Ejercicio 1: una semana mala sugiere ajustar, no retirar. Para retirar hace falta que el daño persista, y el promedio total puede esconder un grupo que ya estaba peor antes del cambio.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No aplica: no discutí en pareja.

## Ejercicio 2: el criterio del fraude

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). Los pagos de noviembre de la Semana 13, con un archivo nuevo, [`tarjetas.csv`](./starter/ejercicio2/tarjetas.csv), que dice si cada tarjeta es nacional o extranjera. Hoy es 14 de diciembre. [`criterio_fraude.py`](./starter/ejercicio2/criterio_fraude.py) tiene los mismos pasos del Ejercicio 1, con el recall en vez del MAE, el costo semanal de la Semana 14 en vez de los pasajeros que pagan de más, y el origen de la tarjeta en vez de la zona. Los pasos 1 a 3 tienen `TODO`. Los pasos 4 (la decisión) y 5 (nuevo: las semanas que todavía no se pueden juzgar) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python criterio_fraude.py`.

**Respuesta 1:** ¿qué decisión te dio la semana del 23 de noviembre? ¿Por qué el script no la juzga todavía, si su recall ya está calculado?

La semana del 23 de noviembre sale `esperar`. Su recall (0.394) ya está calculado, pero la semana no es madura: un fraude puede tardar hasta 21 días en confirmarse, y al 14 de diciembre todavía no pasaron 21 días desde su domingo (29 de noviembre). Ese recall y ese costo son provisionales, porque hay fraudes de esa semana que todavía no llegan como contracargo.

**Respuesta 2:** ¿qué origen de tarjeta te salió para revisar? Ponlo en la unidad de quien paga: de cada 100 compras legítimas de ese grupo, ¿a cuántas el sistema las manda a revisión? ¿Y en el total?

Tarjetas extranjeras: 244 pagos legítimos antes del cambio, con 9.8% de falsas alarmas. De cada 100 compras legítimas con tarjeta extranjera, el sistema manda a revisión a unas 10; en el total, a unas 3.5 de cada 100. Quien paga con tarjeta extranjera tiene casi tres veces más probabilidad de que le frenen una compra legítima.

**Respuesta 3:** ese grupo aparece en las semanas en que el modelo funcionaba bien: el recall era 0.77 y 0.74. ¿Ajustar, retirar o seguir igual? ¿Quién tendría que decidirlo, y qué necesita saber?

Ajustar, no retirar. El modelo funciona en el total, pero las falsas alarmas caen desproporcionadamente sobre un grupo, y cada una tiene costo para el cliente (compra frenada, mala experiencia) aunque en el costo total valga solo 3. Se puede ajustar sin apagarlo: un umbral distinto por origen de tarjeta, o reentrenar con más tarjetas extranjeras. Debería decidirlo producto junto con riesgo y fraude, no solo el equipo de datos. Necesitan saber cuántos fraudes extra dejaría pasar un umbral más alto para extranjeras y cuántas compras legítimas se dejarían de frenar.

**Si terminas antes:** cambia `HOY` a `"2026-12-21"` y corre de nuevo. ¿Qué cambia en la semana del 23, y por qué una semana de espera cambió la decisión?

Con `HOY = "2026-12-21"` la semana del 23 ya es madura: llegaron más contracargos (los fraudes pasan de 66 a 82), el costo sube de 1717 a 2056 y queda sobre el doble de una semana normal (1734). Como la del 16 también estaba sobre ese umbral, se cumplen dos semanas seguidas y la decisión pasa a `retirar`. Una semana de espera cambió la decisión porque la información de la semana estaba incompleta: la semana parecía menos mala de lo que fue.

## Ejercicio 3: el criterio de retirada de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md). Esta vez no hay plantilla.

### Entregable: `docs/criterio_retirada.md`

- **Qué reemplaza al modelo** si se apaga: la línea base de tu PSet 3, una regla o el proceso de antes, y qué pierde quien usa las predicciones mientras tanto.
- **Las condiciones**, cada una con su respuesta (revisar, ajustar o retirar), una métrica que tu monitoreo ya registra (la de desempeño, la de deriva o una de sistema), el umbral, cuántos períodos seguidos tiene que cumplirse y por qué ese número.
- **Al menos una condición por grupo:** el grupo de tus datos donde un error del modelo cae sobre alguien distinto (una zona, un tipo de cliente, un producto), con su métrica desagregada y el mínimo de casos para juzgarlo. Si en tu proyecto ninguno aplica, explica por qué.
- **Qué riesgo justifica cada condición:** operativo (lo que cuesta un error) o ético (a quién perjudica y si puede reclamar).
- **Quién decide y quién se entera** en cada respuesta, y qué tiene que cumplir una versión nueva para volver a producción.
- **Lo que tu criterio no ve:** una situación en que el modelo empeora sin que ninguna condición se cumpla.

**¿Qué condición de tu criterio se hubiera cumplido ya, con los datos de tu monitoreo de las Semanas 13 y 14?**

Solo la de deriva, que es una condición de revisión. El período de prueba comparado con el entrenamiento ya tenía PSI 0.27 en `funder_country_code` (la proporción de financiadores de China bajó de 17% a 7.5%), sobre el umbral de 0.10. Pero ese mismo período dio AUC 0.90, así que la respuesta correcta era revisar y no ajustar: por eso la referencia de deriva quedó en el período de prueba. Con esa referencia, ninguna ventana normal de la simulación superó 0.055. Las condiciones de ajustar y retirar, que usan recall y AUC, todavía no se pueden juzgar: la verdad tarda 365 días.

**¿En qué grupo de tus datos el error del modelo perjudica más, y por qué ese y no otro?**

En los investigadores cuyo país no coincide con el del financiador, sobre todo los del Sur Global. La feature que más pesa (`funder_en_pais_autor`, 0.79 de la importancia) favorece los pares nacionales. Si un financiador abre convocatorias internacionales, al investigador extranjero le cae el falso negativo: no se entera del award. Es el error caro (10 a 1) y nadie puede reclamarlo, porque nadie ve la recomendación que no llegó.

## Antes de la próxima sesión

**Sin lectura nueva.** La próxima sesión es el Laboratorio Integrador II: el recorrido de las Semanas 8 a 15 (warehouse en DuckDB, entrenamiento, registro, predicción por lotes, monitoreo y criterio de retirada) en un solo proyecto, sobre reservas de hotel. Llega con MLflow respondiendo en tu Codespace (`bash .devcontainer/mlflow-server.sh` desde la raíz si no responde). El PSet 4 vence ese día.
